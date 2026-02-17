"""Admin user management endpoints."""

# mypy: disable-error-code="call-arg"
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.messages import ACCOUNT_NOT_FOUND
from app.core.security import get_current_admin
from app.database import get_db
from app.models import Admin, Case, User
from app.schemas import AdminUserListResponse, AdminUserResponse

router = APIRouter()


@router.get("/users", response_model=AdminUserListResponse)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: str | None = Query(None, description="Search by name or email"),
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all users with pagination and search."""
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
        case_count = (
            await db.execute(select(func.count(Case.id)).where(Case.user_id == user.id, Case.is_deleted.is_(False)))
        ).scalar() or 0
        user_responses.append(
            AdminUserResponse(
                id=user.id,
                email=user.email,
                name=user.name,
                is_email_verified=user.is_email_verified,
                created_at=user.created_at,
                updated_at=user.updated_at,
                case_count=case_count,
            )
        )

    return {"users": user_responses, "total": total, "page": page, "page_size": page_size}


@router.get("/users/{user_id}", response_model=AdminUserResponse)
async def get_user_detail(
    user_id: str, current_admin: Admin = Depends(get_current_admin), db: AsyncSession = Depends(get_db)
):
    """Get detailed info of a specific user."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail=ACCOUNT_NOT_FOUND)

    case_count = (
        await db.execute(select(func.count(Case.id)).where(Case.user_id == user.id, Case.is_deleted.is_(False)))
    ).scalar() or 0

    return AdminUserResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        is_email_verified=user.is_email_verified,
        created_at=user.created_at,
        updated_at=user.updated_at,
        case_count=case_count,
    )
