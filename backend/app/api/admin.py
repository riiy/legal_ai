
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from app.database import get_db
from app.models import Admin, Lawyer
from app.schemas import (
    AdminLogin, AdminResponse, AdminAuthResponse,
    LawyerResponse, LawyerListResponse, LawyerVerifyRequest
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
