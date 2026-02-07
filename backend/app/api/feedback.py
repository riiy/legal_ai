from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.models import User, Lawyer, Admin
from app.auth_utils import get_current_user_from_token, get_current_admin
from app.schemas import FeedbackCreate, FeedbackResponse, FeedbackListResponse
from app.services.feedback_service import feedback_service

router = APIRouter(prefix="/feedback", tags=["feedback"])

@router.post("", response_model=FeedbackResponse)
async def create_feedback(
    feedback_data: FeedbackCreate,
    current_user = Depends(get_current_user_from_token),
    db: AsyncSession = Depends(get_db)
):
    user_id = None
    lawyer_id = None
    
    if isinstance(current_user, User):
        user_id = current_user.id
    elif isinstance(current_user, Lawyer):
        lawyer_id = current_user.id
    else:
        # Admins typically don't submit user feedback, but we could allow it. 
        # For now, restriction to User/Lawyer as per spec.
        raise HTTPException(status_code=403, detail="Only users and lawyers can submit feedback")

    return await feedback_service.create_feedback(db, feedback_data, user_id=user_id, lawyer_id=lawyer_id)

@router.get("/admin", response_model=FeedbackListResponse)
async def get_all_feedback(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    feedbacks, total = await feedback_service.get_all_feedback(db, page, page_size)
    return {
        "items": feedbacks,
        "total": total,
        "page": page,
        "page_size": page_size
    }
