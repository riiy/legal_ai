from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import Feedback
from app.schemas import FeedbackCreate
from typing import List, Tuple, Optional

class FeedbackService:
    async def create_feedback(
        self,
        db: AsyncSession,
        feedback_data: FeedbackCreate,
        user_id: Optional[str] = None,
        lawyer_id: Optional[str] = None
    ) -> Feedback:
        feedback = Feedback(
            user_id=user_id,
            lawyer_id=lawyer_id,
            content=feedback_data.content,
            rating=feedback_data.rating
        )
        db.add(feedback)
        await db.flush()
        await db.refresh(feedback)
        return feedback

    async def get_all_feedback(
        self,
        db: AsyncSession,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[Feedback], int]:
        offset = (page - 1) * page_size
        
        # Total count
        count_query = select(func.count(Feedback.id))
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Paginated results
        query = select(Feedback).order_by(Feedback.created_at.desc()).offset(offset).limit(page_size)
        result = await db.execute(query)
        feedbacks = result.scalars().all()
        
        return list(feedbacks), total

feedback_service = FeedbackService()
