"""
Individual scorer implementations for the recommendation engine.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.services.recommendation.location_utils import locations_match
from app.services.recommendation.scorer_base import (
    BaseScorer,
    LawyerScoringContext,
    RecommendContext,
    ScorerResult,
)


class SpecialtyScorer(BaseScorer):
    """Scores lawyers based on specialty matching with the case's legal field."""

    def __init__(self, weight: float = 0.30):
        super().__init__(weight=weight, dimension="specialty")

    async def score(self, lawyer: LawyerScoringContext, context: RecommendContext) -> ScorerResult:
        if not context.legal_field or not lawyer.specialties:
            return self._result(0.0)

        if context.legal_field in lawyer.specialties:
            return self._result(1.0, f"专业领域完全匹配：{context.legal_field}")

        # Partial match: check if legal_field is a substring of any specialty or vice versa
        for spec in lawyer.specialties:
            if context.legal_field in spec or spec in context.legal_field:
                return self._result(0.6, f"专业领域相关：{spec}")

        return self._result(0.0)


class SemanticSimilarityScorer(BaseScorer):
    """Scores lawyers based on semantic similarity between case description and lawyer's classic cases.

    When no embedding similarity is available (e.g. lawyer has no classic cases with embeddings),
    falls back to a baseline score based on specialty match to avoid zeroing out this dimension.
    """

    BASELINE_SCORE = 0.3  # Baseline for lawyers with matching specialty but no embeddings

    def __init__(self, weight: float = 0.20):
        super().__init__(weight=weight, dimension="similarity")

    async def score(self, lawyer: LawyerScoringContext, context: RecommendContext) -> ScorerResult:
        similarity = lawyer.max_classic_case_similarity

        if similarity >= 0.8:
            return self._result(similarity, "经典案例与您的案情高度相似")
        elif similarity >= 0.5:
            return self._result(similarity, "经典案例与您的案情较为相关")
        elif similarity > 0:
            return self._result(similarity, "有相关案例经验")

        # No embedding similarity — provide baseline if specialty matches
        if context.legal_field and lawyer.specialties:
            if context.legal_field in lawyer.specialties:
                return self._result(self.BASELINE_SCORE, "专业领域匹配，暂无案例相似度数据")
            for spec in lawyer.specialties:
                if context.legal_field in spec or spec in context.legal_field:
                    return self._result(self.BASELINE_SCORE * 0.6, "专业领域相关，暂无案例相似度数据")

        return self._result(0.0)


class LocationScorer(BaseScorer):
    """Scores lawyers based on geographic proximity to the case."""

    def __init__(self, weight: float = 0.15):
        super().__init__(weight=weight, dimension="location")

    async def score(self, lawyer: LawyerScoringContext, context: RecommendContext) -> ScorerResult:
        score_val, reason = locations_match(context.location, lawyer.location)

        if score_val > 0:
            return self._result(score_val, reason)

        return self._result(0.0)


class QualificationScorer(BaseScorer):
    """Scores lawyers based on verification, experience, and win rate."""

    def __init__(self, weight: float = 0.15):
        super().__init__(weight=weight, dimension="qualification")

    async def score(self, lawyer: LawyerScoringContext, context: RecommendContext) -> ScorerResult:
        verified_score = 0.4 if lawyer.verified else 0.0
        experience_score = min(lawyer.experience / 20.0, 1.0) * 0.3
        win_rate_score = (lawyer.win_rate or 0) / 100.0 * 0.3

        total = verified_score + experience_score + win_rate_score

        # Build explanation from the strongest factor
        reasons: list[str] = []
        if lawyer.verified:
            reasons.append("已认证律师")
        if lawyer.experience >= 10:
            reasons.append(f"{lawyer.experience}年执业经验")
        elif lawyer.experience >= 5:
            reasons.append(f"{lawyer.experience}年执业经验")
        if (lawyer.win_rate or 0) >= 70:
            reasons.append(f"胜诉率{lawyer.win_rate:.0f}%")

        explanation = "、".join(reasons) if reasons else ""
        return self._result(total, explanation)


class WorkloadScorer(BaseScorer):
    """Penalizes lawyers with too many recent leads to balance workload."""

    MAX_COMFORTABLE_LEADS = 10  # Leads in the last 7 days before penalty kicks in

    def __init__(self, weight: float = 0.05):
        super().__init__(weight=weight, dimension="workload")

    async def score(self, lawyer: LawyerScoringContext, context: RecommendContext) -> ScorerResult:
        if lawyer.recent_lead_count <= self.MAX_COMFORTABLE_LEADS:
            return self._result(1.0, "当前接案量适中")

        # Linear decay from 1.0 to 0.0 as leads go from MAX to MAX*3
        penalty_ratio = min(
            (lawyer.recent_lead_count - self.MAX_COMFORTABLE_LEADS) / (self.MAX_COMFORTABLE_LEADS * 2),
            1.0,
        )
        score_val = 1.0 - penalty_ratio

        if score_val < 0.5:
            return self._result(score_val, "")  # Don't show negative reasons to user
        return self._result(score_val, "当前接案量适中")


class DiversityScorer(BaseScorer):
    """Penalizes lawyers who are over-represented in recent recommendations to ensure diversity."""

    MAX_RECOMMENDATIONS_BEFORE_PENALTY = 20  # In the last 7 days

    def __init__(self, weight: float = 0.05):
        super().__init__(weight=weight, dimension="diversity")

    async def score(self, lawyer: LawyerScoringContext, context: RecommendContext) -> ScorerResult:
        if lawyer.recent_recommendation_count <= self.MAX_RECOMMENDATIONS_BEFORE_PENALTY:
            return self._result(1.0)

        # Gradual penalty
        over_count = lawyer.recent_recommendation_count - self.MAX_RECOMMENDATIONS_BEFORE_PENALTY
        penalty = min(over_count / 30.0, 0.8)  # Max 80% penalty
        return self._result(1.0 - penalty)


class ActivityScorer(BaseScorer):
    """Scores lawyers based on rating and profile freshness."""

    def __init__(self, weight: float = 0.05):
        super().__init__(weight=weight, dimension="activity")

    async def score(self, lawyer: LawyerScoringContext, context: RecommendContext) -> ScorerResult:
        rating_score = (lawyer.rating / 5.0) * 0.6

        # Standardize to UTC for consistent comparison
        now = datetime.now(UTC)
        recent_threshold = now - timedelta(days=7)

        updated_at = lawyer.updated_at
        recency_score = 0.0
        if isinstance(updated_at, datetime):
            # Normalize naive timestamps to UTC for comparison
            if updated_at.tzinfo is None:
                updated_at = updated_at.replace(tzinfo=UTC)
            recency_score = 0.4 if updated_at >= recent_threshold else 0.0

        total = rating_score + recency_score

        reasons: list[str] = []
        if lawyer.rating >= 4.5:
            reasons.append(f"评分{lawyer.rating:.1f}分")

        explanation = "、".join(reasons) if reasons else ""
        return self._result(total, explanation)


# Default scorer pipeline configuration (tuple to prevent accidental mutation)
DEFAULT_SCORERS: tuple[BaseScorer, ...] = (
    SpecialtyScorer(weight=0.25),
    SemanticSimilarityScorer(weight=0.20),
    LocationScorer(weight=0.15),
    QualificationScorer(weight=0.15),
    WorkloadScorer(weight=0.05),
    DiversityScorer(weight=0.05),
    ActivityScorer(weight=0.15),
)
