from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Feedback
from app.schemas import FeedbackCreate


class FeedbackService:
    async def create_feedback(
        self, db: AsyncSession, feedback_data: FeedbackCreate, user_id: str | None = None, lawyer_id: str | None = None
    ) -> Feedback:
        feedback = Feedback(
            user_id=user_id, lawyer_id=lawyer_id, content=feedback_data.content, rating=feedback_data.rating
        )
        db.add(feedback)
        await db.flush()
        await db.refresh(feedback)
        await db.commit()
        return feedback

    async def get_all_feedback(
        self, db: AsyncSession, page: int = 1, page_size: int = 20, status: str | None = None, rating: int | None = None
    ) -> tuple[list[Feedback], int]:
        offset = (page - 1) * page_size

        # Base query
        query = select(Feedback)
        count_query = select(func.count(Feedback.id))

        # Apply filters
        if status:
            query = query.where(Feedback.status == status)
            count_query = count_query.where(Feedback.status == status)

        if rating:
            query = query.where(Feedback.rating == rating)
            count_query = count_query.where(Feedback.rating == rating)

        # Total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # Paginated results
        query = query.order_by(Feedback.created_at.desc()).offset(offset).limit(page_size)
        result = await db.execute(query)
        feedbacks = result.scalars().all()

        return list(feedbacks), total

    async def update_feedback_status(self, db: AsyncSession, feedback_id: str, status: str) -> Feedback | None:
        query = select(Feedback).where(Feedback.id == feedback_id)
        feedback = await db.scalar(query)

        if feedback:
            feedback.status = status
            await db.commit()
            await db.refresh(feedback)

        return feedback


feedback_service = FeedbackService()
