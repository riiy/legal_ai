"""
Database utility functions to eliminate duplicate query patterns.
"""

from typing import TypeVar, Type, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException

T = TypeVar('T')


async def get_or_404(
    db: AsyncSession,
    model: Type[T],
    filters: dict[str, Any],
    detail: str = "资源不存在"
) -> T:
    """
    Get a single record or raise 404.

    Args:
        db: Database session
        model: SQLAlchemy model class
        filters: Dictionary of field: value filters
        detail: Error message if not found

    Returns:
        The found model instance

    Raises:
        HTTPException: 404 if not found

    Example:
        user = await get_or_404(db, User, {"id": user_id}, "用户不存在")
    """
    stmt = select(model)
    for key, value in filters.items():
        stmt = stmt.where(getattr(model, key) == value)
    result = await db.execute(stmt)
    obj = result.scalars().first()
    if not obj:
        raise HTTPException(status_code=404, detail=detail)
    return obj


async def get_by_role_and_email(
    db: AsyncSession,
    role: str,
    email: str
) -> Optional[Any]:
    """
    Get user or lawyer by email based on role.

    Args:
        db: Database session
        role: "user" or "lawyer"
        email: Email address

    Returns:
        User or Lawyer instance, or None if not found

    Example:
        account = await get_by_role_and_email(db, "user", "test@example.com")
    """
    from app.models import User, Lawyer
    from app.core.enums import UserRole

    model = User if role == UserRole.USER.value else Lawyer
    result = await db.execute(select(model).where(model.email == email))
    return result.scalars().first()
