from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case, text
from sqlalchemy.dialects.postgresql import JSONB
from app.models import Lawyer
from app.schemas import RecommendRequest
from datetime import datetime, timedelta
from typing import List

class RecommendationService:
    @staticmethod
    async def get_recommendations(db: AsyncSession, request: RecommendRequest) -> List[Lawyer]:
        # Weighted Scoring Logic
        # 1. Expertise Match (highest weight): +50
        # 2. Verification Status (high weight): +30
        # 3. Location Match (medium weight): +20
        # 4. Rating (medium weight): +10 * (rating / 5)
        # 5. Activity (low weight): +5 (updated within last 7 days)

        # For SQLite compatibility in tests, we'll check the dialect.
        is_postgres = db.bind.dialect.name == "postgresql"
        
        if is_postgres:
            # PostgreSQL specific JSONB containment operator
            expertise_cond = text(f"specialties @> '[\"{request.legal_field}\"]'")
        else:
            # SQLite/Fallback
            expertise_cond = Lawyer.specialties.contains(request.legal_field)

        expertise_score = case(
            (expertise_cond, 50),
            else_=0
        )

        verified_score = case(
            (Lawyer.verified == True, 30),
            else_=0
        )

        location_score = case(
            (Lawyer.location == request.location, 20),
            else_=0
        )

        rating_score = (Lawyer.rating / 5.0) * 10.0

        recent_threshold = datetime.now() - timedelta(days=7)
        activity_score = case(
            (Lawyer.updated_at >= recent_threshold, 5),
            else_=0
        )

        total_score = expertise_score + verified_score + location_score + rating_score + activity_score

        query = (
            select(Lawyer)
            .where(Lawyer.is_email_verified == True) # Only recommend verified emails
            .order_by(total_score.desc(), Lawyer.rating.desc())
            .limit(request.limit)
        )

        result = await db.execute(query)
        return result.scalars().all()