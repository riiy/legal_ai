"""
Recommendation Engine — orchestrates the scorer pipeline.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import or_, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Lawyer
from app.services.recommendation.location_utils import extract_location_from_text
from app.services.recommendation.scorer_base import (
    BaseScorer,
    LawyerScoringContext,
    RecommendContext,
    ScoredLawyer,
)
from app.services.recommendation.scorers import DEFAULT_SCORERS

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """
    Orchestrates the scoring pipeline for lawyer recommendations.

    Usage:
        engine = RecommendationEngine()
        scored_lawyers = await engine.recommend(db, legal_field="刑事辩护", case_description="...")
    """

    def __init__(self, scorers: list[BaseScorer] | None = None):
        self.scorers = scorers or list(DEFAULT_SCORERS)

    async def recommend(
        self,
        db: AsyncSession,
        legal_field: str,
        location: str | None = None,
        user_location: str | None = None,
        case_description: str | None = None,
        limit: int = 5,
    ) -> list[ScoredLawyer]:
        """
        Run the full recommendation pipeline.

        Returns list of ScoredLawyer with per-dimension explanations.
        """
        # 1. Resolve effective location
        effective_location = self._resolve_location(case_description, location, user_location)

        # 2. Generate case embedding (if description provided)
        case_embedding = None
        if case_description:
            case_embedding = await self._get_embedding(case_description)

        # 3. Build context
        context = RecommendContext(
            legal_field=legal_field,
            location=effective_location,
            case_description=case_description,
            case_embedding=case_embedding,
            limit=limit,
        )

        # 4. Fetch candidates with extended data
        candidates = await self._fetch_candidates(db, context)

        if not candidates:
            return []

        # 5. Score all candidates
        scored = []
        for candidate in candidates:
            scored_lawyer = await self._score_candidate(candidate, context)
            scored.append(scored_lawyer)

        # 6. Sort by final score and apply limit
        scored.sort(key=lambda s: s.final_score, reverse=True)

        result = scored[:limit]

        # 7. Log recommendations
        for sl in result:
            logger.debug(
                "Lawyer %s: score=%d%%, highlights=%s",
                sl.lawyer.name,
                sl.match_score_percent,
                sl.match_highlights,
            )

        return result

    def _resolve_location(
        self,
        case_description: str | None,
        location: str | None,
        user_location: str | None,
    ) -> str | None:
        """Resolve effective location with priority: case text > request > IP."""
        if case_description:
            extracted = extract_location_from_text(case_description)
            if extracted:
                logger.info("Extracted location from case description: %s", extracted)
                return extracted

        if location:
            return location

        if user_location:
            logger.info("Using user IP location: %s", user_location)
            return user_location

        return None

    async def _get_embedding(self, text: str) -> list[float] | None:
        """Generate embedding for case description."""
        try:
            from app.services.case_search_service import case_search_service

            return await case_search_service.get_embedding(text)  # type: ignore[return-value]
        except (ImportError, RuntimeError, ValueError, TypeError) as e:
            logger.warning("Failed to generate case embedding: %s", e)
            return None

    async def _fetch_candidates(
        self,
        db: AsyncSession,
        context: RecommendContext,
    ) -> list[LawyerScoringContext]:
        """Fetch eligible lawyers with pre-loaded extended data.

        Uses a two-pass strategy: first try a narrowed query filtered by
        specialty/location, then fall back to all verified lawyers if the
        narrowed set is too small to fill the requested limit.
        """
        # Base condition: email-verified lawyers only
        base_condition = Lawyer.is_email_verified == True  # noqa: E712

        # Build optional pre-filters
        narrowing_filters = []
        if context.legal_field:
            narrowing_filters.append(Lawyer.specialties.contains([context.legal_field]))
        if context.location:
            narrowing_filters.append(Lawyer.location.contains(context.location))

        lawyers = []

        # Pass 1: try narrowed query (specialty OR location match)
        if narrowing_filters:
            narrowed_query = (
                select(Lawyer).where(base_condition, or_(*narrowing_filters)).order_by(Lawyer.rating.desc()).limit(200)
            )
            result = await db.execute(narrowed_query)
            lawyers = list(result.scalars().all())

        # Pass 2: fall back to broader query if not enough candidates
        if len(lawyers) < context.limit:
            broad_query = select(Lawyer).where(base_condition).order_by(Lawyer.rating.desc()).limit(200)
            result = await db.execute(broad_query)
            existing_ids = {l.id for l in lawyers}
            for l in result.scalars().all():
                if l.id not in existing_ids:
                    lawyers.append(l)

        if not lawyers:
            return []

        lawyer_ids = [l.id for l in lawyers]

        # Pre-load extended data in parallel
        async def _empty_dict() -> dict[str, float]:
            return {}

        similarity_coro = (
            self._fetch_similarities(db, context.case_embedding, lawyer_ids)
            if context.case_embedding
            else _empty_dict()
        )
        similarity_map, point_map, lead_count_map, recommendation_count_map = await asyncio.gather(
            similarity_coro,
            self._fetch_point_balances(db, lawyer_ids),
            self._fetch_recent_lead_counts(db, lawyer_ids),
            self._fetch_recent_recommendation_counts(db, lawyer_ids),
        )

        # Build LawyerScoringContext for each lawyer
        candidates = []
        for lawyer in lawyers:
            ctx = LawyerScoringContext(
                id=lawyer.id,
                name=lawyer.name,
                email=lawyer.email,
                law_firm=lawyer.law_firm,
                license_number=lawyer.license_number,
                phone=lawyer.phone,
                specialties=lawyer.specialties or [],
                verified=lawyer.verified,
                rating=lawyer.rating or 0.0,
                review_count=lawyer.review_count or 0,
                case_count=lawyer.case_count or 0,
                experience=lawyer.experience or 0,
                win_rate=lawyer.win_rate or 0.0,
                location=lawyer.location,
                introduction=lawyer.introduction,
                tags=lawyer.tags or [],
                created_at=lawyer.created_at,
                updated_at=lawyer.updated_at,
                is_email_verified=lawyer.is_email_verified,
                max_classic_case_similarity=similarity_map.get(lawyer.id, 0.0),
                point_balance=point_map.get(lawyer.id, 0.0),
                recent_lead_count=lead_count_map.get(lawyer.id, 0),
                recent_recommendation_count=recommendation_count_map.get(lawyer.id, 0),
            )
            candidates.append(ctx)

        return candidates

    async def _fetch_similarities(
        self,
        db: AsyncSession,
        case_embedding: list[float],
        lawyer_ids: list[str],
    ) -> dict[str, float]:
        """Fetch max cosine similarity between case and each lawyer's classic cases."""
        try:
            dialect_name = db.bind.dialect.name if db.bind else None  # type: ignore[union-attr]
        except (AttributeError, TypeError):
            return {}

        if dialect_name != "postgresql":
            return {}

        try:
            embedding_str = "[" + ",".join(str(x) for x in case_embedding) + "]"
            sql = text("""
                SELECT
                    lcc.lawyer_id,
                    MAX(1 - (lcc.embedding <=> CAST(:embedding AS vector))) AS max_similarity
                FROM lawyer_classic_cases lcc
                WHERE lcc.embedding IS NOT NULL
                  AND lcc.lawyer_id = ANY(:lawyer_ids)
                GROUP BY lcc.lawyer_id
            """)
            result = await db.execute(sql, {"embedding": embedding_str, "lawyer_ids": lawyer_ids})
            return {row.lawyer_id: float(row.max_similarity) for row in result.fetchall()}
        except (SQLAlchemyError, ValueError, TypeError) as e:
            logger.warning("Failed to fetch similarities: %s", e)
            return {}

    async def _fetch_point_balances(
        self,
        db: AsyncSession,
        lawyer_ids: list[str],
    ) -> dict[str, float]:
        """Fetch point balances for lawyers."""
        try:
            sql = text("""
                SELECT lawyer_id, balance
                FROM lawyer_point_accounts
                WHERE lawyer_id = ANY(:lawyer_ids)
            """)
            result = await db.execute(sql, {"lawyer_ids": lawyer_ids})
            return {row.lawyer_id: float(row.balance) for row in result.fetchall()}
        except (SQLAlchemyError, ValueError, TypeError) as e:
            logger.debug("Could not fetch point balances: %s", e)
            return {}

    async def _fetch_recent_lead_counts(
        self,
        db: AsyncSession,
        lawyer_ids: list[str],
    ) -> dict[str, int]:
        """Fetch number of leads per lawyer in the last 7 days."""
        try:
            threshold = datetime.now(UTC) - timedelta(days=7)
            sql = text("""
                SELECT lawyer_id, COUNT(*) as lead_count
                FROM lawyer_leads
                WHERE lawyer_id = ANY(:lawyer_ids)
                  AND created_at >= :threshold
                GROUP BY lawyer_id
            """)
            result = await db.execute(sql, {"lawyer_ids": lawyer_ids, "threshold": threshold})
            return {row.lawyer_id: int(row.lead_count) for row in result.fetchall()}
        except (SQLAlchemyError, ValueError, TypeError) as e:
            logger.debug("Could not fetch recent lead counts: %s", e)
            return {}

    async def _fetch_recent_recommendation_counts(
        self,
        db: AsyncSession,
        lawyer_ids: list[str],
    ) -> dict[str, int]:
        """Fetch number of times each lawyer appeared in recommendations (via leads) in the last 7 days."""
        try:
            threshold = datetime.now(UTC) - timedelta(days=7)
            sql = text("""
                SELECT lawyer_id, COUNT(*) as rec_count
                FROM lawyer_leads
                WHERE lawyer_id = ANY(:lawyer_ids)
                  AND created_at >= :threshold
                GROUP BY lawyer_id
            """)
            result = await db.execute(sql, {"lawyer_ids": lawyer_ids, "threshold": threshold})
            return {row.lawyer_id: int(row.rec_count) for row in result.fetchall()}
        except (SQLAlchemyError, ValueError, TypeError) as e:
            logger.debug("Could not fetch recent recommendation counts: %s", e)
            return {}

    async def _score_candidate(
        self,
        candidate: LawyerScoringContext,
        context: RecommendContext,
    ) -> ScoredLawyer:
        """Run all scorers against a single candidate."""
        scored = ScoredLawyer(lawyer=candidate)

        for scorer in self.scorers:
            result = await scorer.score(candidate, context)
            result.weight = scorer.weight
            scored.results.append(result)

        scored.final_score = sum(r.weighted_score for r in scored.results)
        return scored
