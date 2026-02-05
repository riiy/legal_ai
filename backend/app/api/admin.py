
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Admin, Lawyer, User, Case
from app.point_models import UserPointAccount, LawyerPointAccount, PointTransaction
from app.schemas import (
    AdminLogin, AdminResponse, AdminAuthResponse,
    LawyerResponse, LawyerListResponse, LawyerVerifyRequest,
    AdminStatsResponse, UserStatsSummary, LawyerStatsSummary, CaseStatsSummary, PointsStatsSummary,
    AdminUserResponse, AdminUserListResponse,
    AdminCaseResponse, AdminCaseListResponse, AdminCaseStatusUpdate
)
from app.auth_utils import verify_password, create_access_token, get_current_admin

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/auth/login", response_model=AdminAuthResponse)
async def login_admin(credentials: AdminLogin, db: AsyncSession = Depends(get_db)):
    """Admin login endpoint"""
    result = await db.execute(select(Admin).where(Admin.email == credentials.email))
    admin = result.scalars().first()
    
    if not admin or not verify_password(credentials.password, admin.hashed_password):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    
    access_token = create_access_token(data={"sub": admin.email, "role": "admin"})
    
    return {
        "admin": admin,
        "session": {"access_token": access_token, "token_type": "bearer"}
    }

@router.get("/auth/me", response_model=AdminResponse)
async def read_admin_me(current_admin: Admin = Depends(get_current_admin)):
    """Get current admin info"""
    return current_admin


# ==================== Stats Overview ====================

@router.get("/stats", response_model=AdminStatsResponse)
async def get_admin_stats(
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get site-wide statistics for admin dashboard"""
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)
    
    # User stats
    user_total = (await db.execute(select(func.count(User.id)))).scalar() or 0
    user_new_week = (await db.execute(
        select(func.count(User.id)).where(User.created_at >= week_ago)
    )).scalar() or 0
    user_new_month = (await db.execute(
        select(func.count(User.id)).where(User.created_at >= month_ago)
    )).scalar() or 0
    
    # Lawyer stats
    lawyer_total = (await db.execute(select(func.count(Lawyer.id)))).scalar() or 0
    lawyer_verified = (await db.execute(
        select(func.count(Lawyer.id)).where(Lawyer.verified == True)
    )).scalar() or 0
    lawyer_unverified = lawyer_total - lawyer_verified
    lawyer_new_week = (await db.execute(
        select(func.count(Lawyer.id)).where(Lawyer.created_at >= week_ago)
    )).scalar() or 0
    lawyer_new_month = (await db.execute(
        select(func.count(Lawyer.id)).where(Lawyer.created_at >= month_ago)
    )).scalar() or 0
    
    # Case stats
    case_total = (await db.execute(
        select(func.count(Case.id)).where(Case.is_deleted == False)
    )).scalar() or 0
    case_draft = (await db.execute(
        select(func.count(Case.id)).where(Case.is_deleted == False, Case.status == "draft")
    )).scalar() or 0
    case_analyzing = (await db.execute(
        select(func.count(Case.id)).where(Case.is_deleted == False, Case.status == "analyzing")
    )).scalar() or 0
    case_completed = (await db.execute(
        select(func.count(Case.id)).where(Case.is_deleted == False, Case.status == "completed")
    )).scalar() or 0
    case_new_week = (await db.execute(
        select(func.count(Case.id)).where(Case.is_deleted == False, Case.created_at >= week_ago)
    )).scalar() or 0
    case_new_month = (await db.execute(
        select(func.count(Case.id)).where(Case.is_deleted == False, Case.created_at >= month_ago)
    )).scalar() or 0
    
    # Points stats
    user_points_total = (await db.execute(
        select(func.coalesce(func.sum(UserPointAccount.total_earned), 0))
    )).scalar() or 0
    lawyer_points_total = (await db.execute(
        select(func.coalesce(func.sum(LawyerPointAccount.total_earned), 0))
    )).scalar() or 0
    total_issued = user_points_total + lawyer_points_total
    
    user_points_spent = (await db.execute(
        select(func.coalesce(func.sum(UserPointAccount.total_spent), 0))
    )).scalar() or 0
    lawyer_points_spent = (await db.execute(
        select(func.coalesce(func.sum(LawyerPointAccount.total_spent), 0))
    )).scalar() or 0
    total_spent = user_points_spent + lawyer_points_spent
    
    circulating = total_issued - total_spent
    
    return AdminStatsResponse(
        users=UserStatsSummary(total=user_total, new_week=user_new_week, new_month=user_new_month),
        lawyers=LawyerStatsSummary(
            total=lawyer_total, verified=lawyer_verified, unverified=lawyer_unverified,
            new_week=lawyer_new_week, new_month=lawyer_new_month
        ),
        cases=CaseStatsSummary(
            total=case_total, draft=case_draft, analyzing=case_analyzing, completed=case_completed,
            new_week=case_new_week, new_month=case_new_month
        ),
        points=PointsStatsSummary(total_issued=total_issued, total_spent=total_spent, circulating=circulating)
    )


# ==================== User Management ====================

@router.get("/users", response_model=AdminUserListResponse)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """List all users with pagination and search"""
    query = select(User)
    count_query = select(func.count(User.id))
    
    if search:
        search_pattern = f"%{search}%"
        query = query.where((User.name.ilike(search_pattern)) | (User.email.ilike(search_pattern)))
        count_query = count_query.where((User.name.ilike(search_pattern)) | (User.email.ilike(search_pattern)))
    
    total = (await db.execute(count_query)).scalar() or 0
    
    offset = (page - 1) * page_size
    query = query.order_by(User.created_at.desc()).offset(offset).limit(page_size)
    result = await db.execute(query)
    users = result.scalars().all()
    
    # Get case counts for each user
    user_responses = []
    for user in users:
        case_count = (await db.execute(
            select(func.count(Case.id)).where(Case.user_id == user.id, Case.is_deleted == False)
        )).scalar() or 0
        user_responses.append(AdminUserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            is_email_verified=user.is_email_verified,
            created_at=user.created_at,
            updated_at=user.updated_at,
            case_count=case_count
        ))
    
    return {"users": user_responses, "total": total, "page": page, "page_size": page_size}

@router.get("/users/{user_id}", response_model=AdminUserResponse)
async def get_user_detail(
    user_id: str,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get detailed info of a specific user"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    case_count = (await db.execute(
        select(func.count(Case.id)).where(Case.user_id == user.id, Case.is_deleted == False)
    )).scalar() or 0
    
    return AdminUserResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        is_email_verified=user.is_email_verified,
        created_at=user.created_at,
        updated_at=user.updated_at,
        case_count=case_count
    )


# ==================== Case Management ====================

@router.get("/cases", response_model=AdminCaseListResponse)
async def list_cases(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by status"),
    search: Optional[str] = Query(None, description="Search by user email"),
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """List all cases with pagination and filtering"""
    query = select(Case, User).join(User, Case.user_id == User.id).where(Case.is_deleted == False)
    count_query = select(func.count(Case.id)).where(Case.is_deleted == False)
    
    if status:
        query = query.where(Case.status == status)
        count_query = count_query.where(Case.status == status)
    
    if search:
        search_pattern = f"%{search}%"
        query = query.where(User.email.ilike(search_pattern))
        count_query = count_query.join(User, Case.user_id == User.id).where(User.email.ilike(search_pattern))
    
    total = (await db.execute(count_query)).scalar() or 0
    
    offset = (page - 1) * page_size
    query = query.order_by(Case.created_at.desc()).offset(offset).limit(page_size)
    result = await db.execute(query)
    rows = result.all()
    
    case_responses = []
    for case, user in rows:
        case_responses.append(AdminCaseResponse(
            id=case.id,
            user_id=case.user_id,
            user_email=user.email,
            user_name=user.name,
            status=case.status,
            win_rate=case.win_rate,
            total_points_cost=case.total_points_cost or 0,
            created_at=case.created_at,
            updated_at=case.updated_at
        ))
    
    return {"cases": case_responses, "total": total, "page": page, "page_size": page_size}

@router.get("/cases/{case_id}", response_model=AdminCaseResponse)
async def get_case_detail(
    case_id: str,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get detailed info of a specific case"""
    result = await db.execute(
        select(Case, User).join(User, Case.user_id == User.id).where(Case.id == case_id)
    )
    row = result.first()
    
    if not row:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    case, user = row
    return AdminCaseResponse(
        id=case.id,
        user_id=case.user_id,
        user_email=user.email,
        user_name=user.name,
        status=case.status,
        win_rate=case.win_rate,
        total_points_cost=case.total_points_cost or 0,
        created_at=case.created_at,
        updated_at=case.updated_at
    )

@router.put("/cases/{case_id}/status", response_model=AdminCaseResponse)
async def update_case_status(
    case_id: str,
    status_update: AdminCaseStatusUpdate,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Update case status"""
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalars().first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    valid_statuses = ["draft", "analyzing", "completed"]
    if status_update.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"无效状态，必须是: {', '.join(valid_statuses)}")
    
    case.status = status_update.status
    db.add(case)
    await db.commit()
    await db.refresh(case)
    
    # Get user info
    user_result = await db.execute(select(User).where(User.id == case.user_id))
    user = user_result.scalars().first()
    
    return AdminCaseResponse(
        id=case.id,
        user_id=case.user_id,
        user_email=user.email if user else None,
        user_name=user.name if user else None,
        status=case.status,
        win_rate=case.win_rate,
        total_points_cost=case.total_points_cost or 0,
        created_at=case.created_at,
        updated_at=case.updated_at
    )


# ==================== Lawyer Management ====================

@router.get("/lawyers", response_model=LawyerListResponse)
async def list_lawyers(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    verified: Optional[bool] = Query(None, description="Filter by verified status"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """List all lawyers with pagination and filtering"""
    query = select(Lawyer)
    count_query = select(func.count(Lawyer.id))
    
    # Apply filters
    if verified is not None:
        query = query.where(Lawyer.verified == verified)
        count_query = count_query.where(Lawyer.verified == verified)
    
    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            (Lawyer.name.ilike(search_pattern)) |
            (Lawyer.email.ilike(search_pattern)) |
            (Lawyer.law_firm.ilike(search_pattern))
        )
        count_query = count_query.where(
            (Lawyer.name.ilike(search_pattern)) |
            (Lawyer.email.ilike(search_pattern)) |
            (Lawyer.law_firm.ilike(search_pattern))
        )
    
    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.order_by(Lawyer.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    lawyers = result.scalars().all()
    
    return {
        "lawyers": lawyers,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.get("/lawyers/{lawyer_id}", response_model=LawyerResponse)
async def get_lawyer_detail(
    lawyer_id: str,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get detailed info of a specific lawyer"""
    result = await db.execute(select(Lawyer).where(Lawyer.id == lawyer_id))
    lawyer = result.scalars().first()
    
    if not lawyer:
        raise HTTPException(status_code=404, detail="律师不存在")
    
    return lawyer

@router.put("/lawyers/{lawyer_id}/verify", response_model=LawyerResponse)
async def verify_lawyer(
    lawyer_id: str,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Verify a lawyer"""
    result = await db.execute(select(Lawyer).where(Lawyer.id == lawyer_id))
    lawyer = result.scalars().first()
    
    if not lawyer:
        raise HTTPException(status_code=404, detail="律师不存在")
    
    lawyer.verified = True
    db.add(lawyer)
    await db.commit()
    await db.refresh(lawyer)
    
    return lawyer

@router.put("/lawyers/{lawyer_id}/unverify", response_model=LawyerResponse)
async def unverify_lawyer(
    lawyer_id: str,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Revoke lawyer verification"""
    result = await db.execute(select(Lawyer).where(Lawyer.id == lawyer_id))
    lawyer = result.scalars().first()
    
    if not lawyer:
        raise HTTPException(status_code=404, detail="律师不存在")
    
    lawyer.verified = False
    db.add(lawyer)
    await db.commit()
    await db.refresh(lawyer)
    
    return lawyer
