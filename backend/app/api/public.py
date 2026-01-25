
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.database import get_db
from app.models import Lawyer
from app.schemas import LawyerResponse

router = APIRouter(tags=["public"])

@router.get("/lawyers", response_model=dict)
async def get_lawyers(
    specialty: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Lawyer).where(Lawyer.verified == True)
    
    # In a real scenario, we would filter JSONB properly. 
    # For SQLite/Basic PG with simple JSON, this might need specific operator.
    # For now, fetching all relevant and filtering in python for simplicity if dataset is small, 
    # OR using basic text matching if applicable.
    # Given requirements, simple filtering:
    
    result = await db.execute(query)
    lawyers = result.scalars().all()
    
    if specialty:
        lawyers = [l for l in lawyers if specialty in l.specialties]
        
    # Sort by rating descending
    lawyers = sorted(lawyers, key=lambda x: x.rating, reverse=True)
    
    return {"lawyers": lawyers}
