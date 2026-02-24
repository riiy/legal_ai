"""
Lawyer Recommendation Service V3.

Thin wrapper around the modular RecommendationEngine.
Maintains backward compatibility with existing callers.
"""

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Lawyer, LawyerClassicCase
from app.schemas import RecommendRequest
from app.services.recommendation.engine import RecommendationEngine
from app.services.recommendation.scorer_base import ScoredLawyer

logger = logging.getLogger(__name__)

# Singleton engine instance
_engine = RecommendationEngine()


class RecommendationService:
    """Service for recommending lawyers based on case details."""

    @staticmethod
    async def get_recommendations(db: AsyncSession, request: RecommendRequest) -> list[Lawyer]:
        """
        Backward-compatible method: returns plain Lawyer objects.
        Use get_scored_recommendations() for explainability data.
        """
        scored = await RecommendationService.get_scored_recommendations(db, request)
        return [sl.to_lawyer() for sl in scored]

    @staticmethod
    async def get_scored_recommendations(
        db: AsyncSession,
        request: RecommendRequest,
        user_location_override: str | None = None,
    ) -> list[ScoredLawyer]:
        """
        Enhanced method returning scored lawyers with explainability.

        Args:
            user_location_override: If provided, takes precedence over request.user_location.
                Used by the API layer to inject IP-resolved location without mutating the request.
        """
        return await _engine.recommend(
            db=db,
            legal_field=request.legal_field,
            location=request.location,
            user_location=user_location_override or request.user_location,
            case_description=request.case_description,
            limit=request.limit,
        )

    @staticmethod
    async def generate_classic_case_embedding(db: AsyncSession, classic_case: LawyerClassicCase) -> list[float] | None:
        """
        Generate embedding for a classic case.
        Call this when creating or updating a classic case.
        """
        try:
            from app.services.case_search_service import case_search_service

            if not case_search_service.client:
                logger.warning("OpenAI client not configured, skipping embedding generation")
                return None

            searchable_text = classic_case.get_searchable_text()
            if not searchable_text:
                return None

            embedding = await case_search_service.get_embedding(searchable_text)
            return embedding
        except Exception as e:
            logger.error("Failed to generate embedding for classic case %s: %s", classic_case.id, e)
            return None
