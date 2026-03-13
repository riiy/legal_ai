"""
Unit tests for individual recommendation scorers.

These tests are pure unit tests with NO database dependency.
They use synchronous wrappers around the async scorer methods.
"""

import asyncio
from datetime import datetime, timedelta

import pytest

from app.services.recommendation.scorer_base import LawyerScoringContext, RecommendContext
from app.services.recommendation.scorers import (
    ActivityScorer,
    DiversityScorer,
    LocationScorer,
    QualificationScorer,
    SemanticSimilarityScorer,
    SpecialtyScorer,
    WorkloadScorer,
)


def _make_lawyer(**overrides) -> LawyerScoringContext:
    """Helper to create a LawyerScoringContext with sane defaults."""
    defaults = {
        "id": "test-id",
        "name": "Test Lawyer",
        "email": "test@example.com",
        "law_firm": "Test Firm",
        "license_number": "T001",
        "phone": "111",
        "specialties": ["Criminal Defense"],
        "verified": True,
        "rating": 4.5,
        "review_count": 10,
        "case_count": 50,
        "experience": 10,
        "win_rate": 75.0,
        "location": "北京",
        "introduction": "Experienced lawyer",
        "tags": [],
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "is_email_verified": True,
        "max_classic_case_similarity": 0.0,
        "point_balance": 0.0,
        "recent_lead_count": 0,
        "recent_recommendation_count": 0,
    }
    defaults.update(overrides)
    return LawyerScoringContext(**defaults)


def _make_context(**overrides) -> RecommendContext:
    """Helper to create a RecommendContext with sane defaults."""
    defaults = {
        "legal_field": "Criminal Defense",
        "location": "北京",
        "limit": 5,
    }
    defaults.update(overrides)
    return RecommendContext(**defaults)


def _run(coro):
    """Run an async coroutine synchronously."""
    return asyncio.get_event_loop().run_until_complete(coro)


# ---- SpecialtyScorer ----


def test_specialty_scorer_exact_match():
    scorer = SpecialtyScorer(weight=0.30)
    lawyer = _make_lawyer(specialties=["Criminal Defense", "Family Law"])
    context = _make_context(legal_field="Criminal Defense")

    result = _run(scorer.score(lawyer, context))
    assert result.score == 1.0
    assert result.dimension == "specialty"
    assert "完全匹配" in result.explanation


def test_specialty_scorer_partial_match():
    scorer = SpecialtyScorer(weight=0.30)
    lawyer = _make_lawyer(specialties=["Criminal Defense Litigation"])
    context = _make_context(legal_field="Criminal Defense")

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.6
    assert "相关" in result.explanation


def test_specialty_scorer_no_match():
    scorer = SpecialtyScorer(weight=0.30)
    lawyer = _make_lawyer(specialties=["Family Law"])
    context = _make_context(legal_field="Criminal Defense")

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.0


# ---- SemanticSimilarityScorer ----


def test_similarity_scorer_high():
    scorer = SemanticSimilarityScorer(weight=0.25)
    lawyer = _make_lawyer(max_classic_case_similarity=0.85)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.85
    assert "高度相似" in result.explanation


def test_similarity_scorer_medium():
    scorer = SemanticSimilarityScorer(weight=0.25)
    lawyer = _make_lawyer(max_classic_case_similarity=0.6)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.6
    assert "较为相关" in result.explanation


def test_similarity_scorer_zero():
    scorer = SemanticSimilarityScorer(weight=0.20)
    lawyer = _make_lawyer(max_classic_case_similarity=0.0, specialties=["Family Law"])
    context = _make_context(legal_field="Criminal Defense")

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.0


def test_similarity_scorer_baseline_exact_specialty():
    """When no embedding similarity exists but specialty matches, provide baseline score."""
    scorer = SemanticSimilarityScorer(weight=0.20)
    lawyer = _make_lawyer(max_classic_case_similarity=0.0, specialties=["Criminal Defense"])
    context = _make_context(legal_field="Criminal Defense")

    result = _run(scorer.score(lawyer, context))
    assert result.score == pytest.approx(0.3, abs=0.01)
    assert "专业领域匹配" in result.explanation


def test_similarity_scorer_baseline_partial_specialty():
    """When no embedding but partial specialty match, provide reduced baseline."""
    scorer = SemanticSimilarityScorer(weight=0.20)
    lawyer = _make_lawyer(max_classic_case_similarity=0.0, specialties=["Criminal Defense Litigation"])
    context = _make_context(legal_field="Criminal Defense")

    result = _run(scorer.score(lawyer, context))
    assert result.score == pytest.approx(0.18, abs=0.01)
    assert "专业领域相关" in result.explanation


# ---- LocationScorer ----


def test_location_scorer_exact_match():
    scorer = LocationScorer(weight=0.15)
    lawyer = _make_lawyer(location="北京")
    context = _make_context(location="北京")

    result = _run(scorer.score(lawyer, context))
    assert result.score == 1.0
    assert "同城" in result.explanation


def test_location_scorer_province_match():
    scorer = LocationScorer(weight=0.15)
    lawyer = _make_lawyer(location="深圳")
    context = _make_context(location="广州")

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.5
    assert "同省" in result.explanation


def test_location_scorer_no_match():
    scorer = LocationScorer(weight=0.15)
    lawyer = _make_lawyer(location="上海")
    context = _make_context(location="北京")

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.0


def test_location_scorer_no_location():
    scorer = LocationScorer(weight=0.15)
    lawyer = _make_lawyer(location=None)
    context = _make_context(location=None)

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.0


def test_location_scorer_district_to_city():
    """District-level address should match city-level after normalization."""
    scorer = LocationScorer(weight=0.15)
    lawyer = _make_lawyer(location="北京市朝阳区")
    context = _make_context(location="北京")

    result = _run(scorer.score(lawyer, context))
    assert result.score == 1.0
    assert "同城" in result.explanation


def test_location_scorer_neighboring_cities():
    """Neighboring cities (e.g. 北京/天津) should get 0.3 score."""
    scorer = LocationScorer(weight=0.15)
    lawyer = _make_lawyer(location="天津")
    context = _make_context(location="北京")

    result = _run(scorer.score(lawyer, context))
    assert result.score == pytest.approx(0.3, abs=0.01)
    assert "临近城市" in result.explanation


# ---- QualificationScorer ----


def test_qualification_scorer_full_marks():
    scorer = QualificationScorer(weight=0.15)
    lawyer = _make_lawyer(verified=True, experience=20, win_rate=100.0)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score == pytest.approx(1.0, abs=0.01)
    assert "已认证" in result.explanation


def test_qualification_scorer_unverified_low_experience():
    scorer = QualificationScorer(weight=0.15)
    lawyer = _make_lawyer(verified=False, experience=2, win_rate=30.0)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score < 0.3


# ---- WorkloadScorer ----


def test_workload_scorer_low_load():
    scorer = WorkloadScorer(weight=0.05)
    lawyer = _make_lawyer(recent_lead_count=5)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score == 1.0
    assert "适中" in result.explanation


def test_workload_scorer_heavy_load():
    scorer = WorkloadScorer(weight=0.05)
    lawyer = _make_lawyer(recent_lead_count=30)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score == 0.0


def test_workload_scorer_moderate_load():
    scorer = WorkloadScorer(weight=0.05)
    lawyer = _make_lawyer(recent_lead_count=15)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert 0.0 < result.score < 1.0


# ---- DiversityScorer ----


def test_diversity_scorer_not_overrepresented():
    scorer = DiversityScorer(weight=0.05)
    lawyer = _make_lawyer(recent_recommendation_count=5)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score == 1.0


def test_diversity_scorer_overrepresented():
    scorer = DiversityScorer(weight=0.05)
    lawyer = _make_lawyer(recent_recommendation_count=50)
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score == pytest.approx(0.2, abs=0.01)


# ---- ActivityScorer ----


def test_activity_scorer_high_rating_recent():
    scorer = ActivityScorer(weight=0.05)
    lawyer = _make_lawyer(rating=5.0, updated_at=datetime.now())
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score == 1.0
    assert "评分" in result.explanation


def test_activity_scorer_low_rating_stale():
    scorer = ActivityScorer(weight=0.05)
    lawyer = _make_lawyer(rating=2.0, updated_at=datetime.now() - timedelta(days=30))
    context = _make_context()

    result = _run(scorer.score(lawyer, context))
    assert result.score < 0.5


# ---- Explainability Output ----


def test_scorer_result_weighted_score():
    scorer = SpecialtyScorer(weight=0.30)
    lawyer = _make_lawyer(specialties=["Criminal Defense"])
    context = _make_context(legal_field="Criminal Defense")

    result = _run(scorer.score(lawyer, context))
    assert result.weighted_score == pytest.approx(0.30, abs=0.001)


def test_scorer_result_dimensions_are_unique():
    """All default scorers should have unique dimension names."""
    from app.services.recommendation.scorers import DEFAULT_SCORERS

    dimensions = [s.dimension for s in DEFAULT_SCORERS]
    assert len(dimensions) == len(set(dimensions))


def test_scorer_weights_sum_to_one():
    """Default scorer weights should sum to 1.0."""
    from app.services.recommendation.scorers import DEFAULT_SCORERS

    total = sum(s.weight for s in DEFAULT_SCORERS)
    assert total == pytest.approx(1.0, abs=0.01)


# ---- Location Utils ----


def test_extract_location_from_text():
    from app.services.recommendation.location_utils import extract_location_from_text

    assert extract_location_from_text("我在北京工作") == "北京"
    assert extract_location_from_text("深圳南山区") == "深圳"
    assert extract_location_from_text("no location here") is None
    assert extract_location_from_text("") is None
    assert extract_location_from_text("乌鲁木齐的案件") == "乌鲁木齐"


def test_locations_match():
    from app.services.recommendation.location_utils import locations_match

    score, reason = locations_match("北京", "北京")
    assert score == 1.0

    score, reason = locations_match("深圳", "广州")
    assert score == 0.5

    score, reason = locations_match("北京", "上海")
    assert score == 0.0

    score, reason = locations_match(None, "北京")
    assert score == 0.0


# ---- Backward Compatibility ----


def test_to_lawyer_backward_compatibility():
    """ScoredLawyer.to_lawyer() should produce a Lawyer ORM object with all fields."""
    from app.services.recommendation.scorer_base import ScoredLawyer

    lawyer_ctx = _make_lawyer(
        id="abc-123",
        name="Test",
        email="t@example.com",
        win_rate=85.0,
    )
    scored = ScoredLawyer(lawyer=lawyer_ctx, final_score=0.75)
    orm_lawyer = scored.to_lawyer()

    assert orm_lawyer.id == "abc-123"
    assert orm_lawyer.name == "Test"
    assert orm_lawyer.email == "t@example.com"
    assert orm_lawyer.win_rate == 85.0
    assert orm_lawyer.hashed_password == ""  # Placeholder, not None
    assert orm_lawyer.is_email_verified is True


# ---- Location Resolution Priority ----


def test_resolve_location_priority():
    """Location priority: case text > explicit location > user_location."""
    from app.services.recommendation.engine import RecommendationEngine

    engine = RecommendationEngine()

    # Case text extraction wins
    result = engine._resolve_location("我在北京工作", "上海", "深圳")
    assert result == "北京"

    # Explicit location wins when no text extraction
    result = engine._resolve_location("no location", "上海", "深圳")
    assert result == "上海"

    # User location as fallback
    result = engine._resolve_location("no location", None, "深圳")
    assert result == "深圳"

    # None when nothing available
    result = engine._resolve_location(None, None, None)
    assert result is None


# ---- Match Highlights Ordering ----


def test_match_highlights_ordering():
    """Match highlights should be sorted by weighted score, top 3 only."""
    from app.services.recommendation.scorer_base import ScoredLawyer, ScorerResult

    lawyer_ctx = _make_lawyer()
    scored = ScoredLawyer(lawyer=lawyer_ctx)
    scored.results = [
        ScorerResult(score=0.5, dimension="a", explanation="Low", weight=0.1),
        ScorerResult(score=1.0, dimension="b", explanation="High", weight=0.3),
        ScorerResult(score=0.8, dimension="c", explanation="Mid", weight=0.2),
        ScorerResult(score=0.9, dimension="d", explanation="Also high", weight=0.25),
    ]

    highlights = scored.match_highlights
    assert len(highlights) == 3
    assert highlights[0] == "High"  # 1.0 * 0.3 = 0.30
    assert highlights[1] == "Also high"  # 0.9 * 0.25 = 0.225
    assert highlights[2] == "Mid"  # 0.8 * 0.2 = 0.16
