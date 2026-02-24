"""
Abstract base class for recommendation scorers.
"""

from __future__ import annotations

import datetime as dt
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ScorerResult:
    """Result from a single scorer evaluation."""

    score: float  # 0.0 - 1.0 normalized
    dimension: str  # e.g. "specialty", "location"
    explanation: str  # Human-readable Chinese reason
    weight: float = 0.0  # Populated by engine

    @property
    def weighted_score(self) -> float:
        return self.score * self.weight


@dataclass
class LawyerScoringContext:
    """Pre-loaded data for a single lawyer candidate."""

    id: str
    name: str
    email: str
    law_firm: str
    license_number: str
    phone: str
    specialties: list[str]
    verified: bool
    rating: float
    review_count: int
    case_count: int
    experience: int
    win_rate: float
    location: str | None
    introduction: str | None
    tags: list[str]
    created_at: dt.datetime
    updated_at: dt.datetime
    is_email_verified: bool

    # Extended data loaded by the engine
    max_classic_case_similarity: float = 0.0
    point_balance: float = 0.0
    recent_lead_count: int = 0
    recent_recommendation_count: int = 0


@dataclass
class RecommendContext:
    """Request context for scoring."""

    legal_field: str
    location: str | None = None
    case_description: str | None = None
    case_embedding: list[float] | None = None
    limit: int = 5


@dataclass
class ScoredLawyer:
    """A lawyer with all scoring results."""

    lawyer: LawyerScoringContext
    results: list[ScorerResult] = field(default_factory=list)
    final_score: float = 0.0

    @property
    def match_score_percent(self) -> int:
        """Final score as 0-100 integer."""
        return min(100, max(0, round(self.final_score * 100)))

    @property
    def match_highlights(self) -> list[str]:
        """Top 3 non-empty explanations, sorted by weighted score."""
        scored = [(r.weighted_score, r.explanation) for r in self.results if r.explanation]
        scored.sort(key=lambda x: x[0], reverse=True)
        return [explanation for _, explanation in scored[:3]]

    def to_lawyer(self):
        """Convert back to a Lawyer ORM object for backward compatibility."""
        from app.models import Lawyer

        return Lawyer(
            id=self.lawyer.id,
            email=self.lawyer.email,
            name=self.lawyer.name,
            hashed_password="",  # Not exposed; required by ORM column
            law_firm=self.lawyer.law_firm,
            license_number=self.lawyer.license_number,
            phone=self.lawyer.phone,
            specialties=self.lawyer.specialties,
            verified=self.lawyer.verified,
            rating=self.lawyer.rating,
            review_count=self.lawyer.review_count,
            case_count=self.lawyer.case_count,
            experience=self.lawyer.experience,
            win_rate=self.lawyer.win_rate,
            location=self.lawyer.location,
            introduction=self.lawyer.introduction,
            tags=self.lawyer.tags,
            created_at=self.lawyer.created_at,
            updated_at=self.lawyer.updated_at,
            is_email_verified=self.lawyer.is_email_verified,
        )


class BaseScorer(ABC):
    """Abstract base class for all scorers."""

    def __init__(self, weight: float, dimension: str):
        self.weight = weight
        self.dimension = dimension

    @abstractmethod
    async def score(self, lawyer: LawyerScoringContext, context: RecommendContext) -> ScorerResult:
        """Score a single lawyer. Must return ScorerResult with score in [0.0, 1.0]."""
        ...

    def _result(self, score: float, explanation: str = "") -> ScorerResult:
        """Helper to build a ScorerResult with this scorer's metadata."""
        return ScorerResult(
            score=max(0.0, min(1.0, score)),
            dimension=self.dimension,
            explanation=explanation,
            weight=self.weight,
        )
