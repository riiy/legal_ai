"""Admin case management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.messages import CASE_NOT_FOUND
from app.core.security import get_current_admin
from app.database import get_db
from app.models import Admin, Case, User
from app.schemas import AdminCaseListResponse, AdminCaseResponse, AdminCaseStatusUpdate

router = APIRouter()


@router.get("/cases", response_model=AdminCaseListResponse)
async def list_cases(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status: str | None = Query(None, description="Filter by status"),
    search: str | None = Query(None, description="Search by user email"),
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all cases with pagination and filtering."""
    query = select(Case, User).join(User, Case.user_id == User.id).where(Case.is_deleted.is_(False))
    count_query = select(func.count(Case.id)).where(Case.is_deleted.is_(False))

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
        case_responses.append(
            AdminCaseResponse(
                id=case.id,
                user_id=case.user_id,
                user_email=user.email,
                user_name=user.name,
                status=case.status,
                win_rate=case.win_rate,
                total_points_cost=case.total_points_cost or 0,
                created_at=case.created_at,
                updated_at=case.updated_at,
            )
        )

    return {"cases": case_responses, "total": total, "page": page, "page_size": page_size}


@router.get("/cases/{case_id}", response_model=AdminCaseResponse)
async def get_case_detail(
    case_id: str, current_admin: Admin = Depends(get_current_admin), db: AsyncSession = Depends(get_db)
):
    """Get detailed info of a specific case."""
    result = await db.execute(select(Case, User).join(User, Case.user_id == User.id).where(Case.id == case_id))
    row = result.first()

    if not row:
        raise HTTPException(status_code=404, detail=CASE_NOT_FOUND)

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
        updated_at=case.updated_at,
    )


@router.put("/cases/{case_id}/status", response_model=AdminCaseResponse)
async def update_case_status(
    case_id: str,
    status_update: AdminCaseStatusUpdate,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update case status."""
    result = await db.execute(select(Case).where(Case.id == case_id))
    case = result.scalars().first()

    if not case:
        raise HTTPException(status_code=404, detail=CASE_NOT_FOUND)

    valid_statuses = ["draft", "analyzed", "completed"]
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
        updated_at=case.updated_at,
    )
