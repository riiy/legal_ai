"""Admin lawyer management endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models import Admin, Lawyer
from app.schemas import LawyerResponse, LawyerListResponse
from app.core.security import get_current_admin
from app.core.messages import LAWYER_NOT_FOUND

router = APIRouter()


@router.get("/lawyers", response_model=LawyerListResponse)
async def list_lawyers(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    verified: Optional[bool] = Query(None, description="Filter by verified status"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """List all lawyers with pagination and filtering."""
    query = select(Lawyer)
    count_query = select(func.count(Lawyer.id))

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

    total_result = await db.execute(count_query)
    total = total_result.scalar()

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
    """Get detailed info of a specific lawyer."""
    result = await db.execute(select(Lawyer).where(Lawyer.id == lawyer_id))
    lawyer = result.scalars().first()

    if not lawyer:
        raise HTTPException(status_code=404, detail=LAWYER_NOT_FOUND)

    return lawyer


@router.put("/lawyers/{lawyer_id}/verify", response_model=LawyerResponse)
async def verify_lawyer(
    lawyer_id: str,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Verify a lawyer."""
    result = await db.execute(select(Lawyer).where(Lawyer.id == lawyer_id))
    lawyer = result.scalars().first()

    if not lawyer:
        raise HTTPException(status_code=404, detail=LAWYER_NOT_FOUND)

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
    """Revoke lawyer verification."""
    result = await db.execute(select(Lawyer).where(Lawyer.id == lawyer_id))
    lawyer = result.scalars().first()

    if not lawyer:
        raise HTTPException(status_code=404, detail=LAWYER_NOT_FOUND)

    lawyer.verified = False
    db.add(lawyer)
    await db.commit()
    await db.refresh(lawyer)

    return lawyer
