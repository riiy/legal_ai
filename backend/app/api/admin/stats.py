"""Admin dashboard statistics endpoints."""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_admin
from app.database import get_db
from app.models import Admin, Case, Lawyer, User
from app.point_models import LawyerPointAccount, UserPointAccount
from app.schemas import (
    AdminStatsResponse,
    CaseStatsSummary,
    LawyerStatsSummary,
    PointsStatsSummary,
    UserStatsSummary,
)

router = APIRouter()


@router.get("/stats", response_model=AdminStatsResponse)
async def get_admin_stats(current_admin: Admin = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    """Get site-wide statistics for admin dashboard."""
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    # User stats
    user_total = (await db.execute(select(func.count(User.id)))).scalar() or 0
    user_verified = (
        await db.execute(select(func.count(User.id)).where(User.is_email_verified.is_(True)))
    ).scalar() or 0
    user_unverified = user_total - user_verified
    user_new_week = (await db.execute(select(func.count(User.id)).where(User.created_at >= week_ago))).scalar() or 0
    user_new_month = (await db.execute(select(func.count(User.id)).where(User.created_at >= month_ago))).scalar() or 0

    # Lawyer stats
    lawyer_total = (await db.execute(select(func.count(Lawyer.id)))).scalar() or 0
    lawyer_verified = (await db.execute(select(func.count(Lawyer.id)).where(Lawyer.verified))).scalar() or 0
    lawyer_unverified = lawyer_total - lawyer_verified
    lawyer_new_week = (
        await db.execute(select(func.count(Lawyer.id)).where(Lawyer.created_at >= week_ago))
    ).scalar() or 0
    lawyer_new_month = (
        await db.execute(select(func.count(Lawyer.id)).where(Lawyer.created_at >= month_ago))
    ).scalar() or 0

    # Case stats
    case_total = (await db.execute(select(func.count(Case.id)).where(Case.is_deleted.is_(False)))).scalar() or 0
    case_draft = (
        await db.execute(select(func.count(Case.id)).where(Case.is_deleted.is_(False), Case.status == "draft"))
    ).scalar() or 0
    case_analyzed = (
        await db.execute(select(func.count(Case.id)).where(Case.is_deleted.is_(False), Case.status == "analyzed"))
    ).scalar() or 0
    case_completed = (
        await db.execute(select(func.count(Case.id)).where(Case.is_deleted.is_(False), Case.status == "completed"))
    ).scalar() or 0
    case_new_week = (
        await db.execute(select(func.count(Case.id)).where(Case.is_deleted.is_(False), Case.created_at >= week_ago))
    ).scalar() or 0
    case_new_month = (
        await db.execute(select(func.count(Case.id)).where(Case.is_deleted.is_(False), Case.created_at >= month_ago))
    ).scalar() or 0

    # Points stats
    user_points_total = (
        await db.execute(select(func.coalesce(func.sum(UserPointAccount.total_earned), 0)))
    ).scalar() or 0
    lawyer_points_total = (
        await db.execute(select(func.coalesce(func.sum(LawyerPointAccount.total_earned), 0)))
    ).scalar() or 0
    total_issued = user_points_total + lawyer_points_total

    user_points_spent = (
        await db.execute(select(func.coalesce(func.sum(UserPointAccount.total_spent), 0)))
    ).scalar() or 0
    lawyer_points_spent = (
        await db.execute(select(func.coalesce(func.sum(LawyerPointAccount.total_spent), 0)))
    ).scalar() or 0
    total_spent = user_points_spent + lawyer_points_spent

    circulating = total_issued - total_spent

    return AdminStatsResponse(
        users=UserStatsSummary(
            total=user_total,
            verified=user_verified,
            unverified=user_unverified,
            new_week=user_new_week,
            new_month=user_new_month,
        ),
        lawyers=LawyerStatsSummary(
            total=lawyer_total,
            verified=lawyer_verified,
            unverified=lawyer_unverified,
            new_week=lawyer_new_week,
            new_month=lawyer_new_month,
        ),
        cases=CaseStatsSummary(
            total=case_total,
            draft=case_draft,
            analyzed=case_analyzed,
            completed=case_completed,
            new_week=case_new_week,
            new_month=case_new_month,
        ),
        points=PointsStatsSummary(total_issued=total_issued, total_spent=total_spent, circulating=circulating),
    )
