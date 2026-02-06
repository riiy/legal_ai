
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models import User, Lawyer, LawyerLead
from app.auth_utils import get_current_user, get_current_lawyer
from app.services.lead_service import lead_service
from app.schemas import LawyerLeadResponse
from pydantic import BaseModel, Field, ConfigDict

router = APIRouter(prefix="/lawyer/leads", tags=["lawyer-leads"])

class LeadCreateRequest(BaseModel):
    case_id: str = Field(..., alias="case_id")
    lawyer_id: str = Field(..., alias="lawyer_id")

    model_config = ConfigDict(populate_by_name=True)

from sqlalchemy.orm import joinedload

@router.get("/contacted/{case_id}", response_model=List[str])
async def get_contacted_lawyers(
    case_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户已联系的律师ID列表"""
    result = await db.execute(
        select(LawyerLead.lawyer_id)
        .where(
            LawyerLead.case_id == case_id,
            LawyerLead.user_id == current_user.id
        )
    )
    lawyer_ids = [row[0] for row in result.fetchall()]
    return lawyer_ids


@router.post("/create", response_model=LawyerLeadResponse)
async def create_lead(
    req: LeadCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """用户申请联系律师，创建案源"""
    lead = await lead_service.create_lead(
        db=db,
        case_id=req.case_id,
        lawyer_id=req.lawyer_id,
        user_id=current_user.id
    )
    lead_id = lead.id
    await db.commit()
    
    # Re-fetch with joinedload after commit/refresh to ensure relationship is loaded
    result = await db.execute(
        select(LawyerLead)
        .options(joinedload(LawyerLead.case))
        .where(LawyerLead.id == lead_id)
    )
    lead_with_case = result.scalars().first()
    return LawyerLeadResponse.model_validate(lead_with_case)

@router.get("", response_model=List[LawyerLeadResponse])
async def get_lawyer_leads(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """律师获取自己的定向案源列表"""
    leads = await lead_service.get_lawyer_leads(db, current_lawyer.id)
    return [LawyerLeadResponse.model_validate(l) for l in leads]

@router.post("/{lead_id}/unlock")
async def unlock_lead(
    lead_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """律师免费解锁定向案源"""
    success, message = await lead_service.process_free_unlock(
        db=db,
        lead_id=lead_id,
        lawyer_id=current_lawyer.id
    )
    if not success:
        raise HTTPException(status_code=400, detail=message)
    await db.commit()
    return {"success": True, "message": message}
