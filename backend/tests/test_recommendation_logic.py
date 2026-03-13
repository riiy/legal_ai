from datetime import datetime

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Lawyer
from app.schemas import RecommendRequest
from app.services.recommendation_service import RecommendationService


@pytest_asyncio.fixture
async def sample_lawyers(session: AsyncSession):
    lawyers = [
        Lawyer(
            email="perfect@example.com",
            name="Perfect Match",
            hashed_password="...",
            law_firm="Firm A",
            license_number="A1",
            phone="111",
            specialties=["Criminal Defense"],
            verified=True,
            is_email_verified=True,
            rating=5.0,
            location="Beijing",
            experience=10,
            win_rate=80.0,
            updated_at=datetime.now(),
        ),
        Lawyer(
            email="expertise@example.com",
            name="Expertise Match",
            hashed_password="...",
            law_firm="Firm B",
            license_number="B1",
            phone="222",
            specialties=["Criminal Defense"],
            verified=False,
            is_email_verified=True,
            rating=4.5,
            location="Shanghai",
            experience=5,
            win_rate=60.0,
            updated_at=datetime.now(),
        ),
        Lawyer(
            email="location@example.com",
            name="Location Match",
            hashed_password="...",
            law_firm="Firm C",
            license_number="C1",
            phone="333",
            specialties=["Family Law"],
            verified=True,
            is_email_verified=True,
            rating=4.8,
            location="Beijing",
            experience=8,
            win_rate=70.0,
            updated_at=datetime.now(),
        ),
        Lawyer(
            email="top_rated@example.com",
            name="Top Rated Fallback",
            hashed_password="...",
            law_firm="Firm D",
            license_number="D1",
            phone="444",
            specialties=["Corporate Law"],
            verified=True,
            is_email_verified=True,
            rating=5.0,
            location="Shenzhen",
            experience=15,
            win_rate=90.0,
            updated_at=datetime.now(),
        ),
        Lawyer(
            email="unverified@example.com",
            name="Unverified Email",
            hashed_password="...",
            law_firm="Firm E",
            license_number="E1",
            phone="555",
            specialties=["Criminal Defense"],
            verified=True,
            is_email_verified=False,  # Should not appear
            rating=5.0,
            location="Beijing",
            experience=20,
            win_rate=95.0,
            updated_at=datetime.now(),
        ),
    ]
    session.add_all(lawyers)
    await session.commit()
    return lawyers


@pytest.mark.asyncio
async def test_strict_matching(session: AsyncSession, sample_lawyers):
    # Perfect candidate: Expertise + Location + Verified + Active
    request = RecommendRequest(
        legal_field="Criminal Defense",
        location="Beijing",
        user_location=None,
        case_id=None,
        case_description=None,
        limit=5,
    )
    results = await RecommendationService.get_recommendations(session, request)
    assert len(results) > 0
    assert results[0].name == "Perfect Match"
    # Unverified email should be excluded
    assert all(l.is_email_verified for l in results)


@pytest.mark.asyncio
async def test_scored_recommendations_include_explanations(session: AsyncSession, sample_lawyers):
    """New test: verify that scored recommendations include explainability data."""
    request = RecommendRequest(
        legal_field="Criminal Defense",
        location="Beijing",
        user_location=None,
        case_id=None,
        case_description=None,
        limit=5,
    )
    scored = await RecommendationService.get_scored_recommendations(session, request)
    assert len(scored) > 0

    top = scored[0]
    assert top.match_score_percent > 0
    assert len(top.results) == 7  # One per active scorer (DiversityScorer now enabled)
    assert all(r.dimension for r in top.results)
    assert len(top.match_highlights) > 0


@pytest.mark.asyncio
async def test_partial_matching_expertise_v_location(session: AsyncSession, sample_lawyers):
    # With the new engine, specialty match is the strongest factor (0.30 weight)
    # Perfect Match has specialty match + verified + experience
    # Expertise Match has specialty match but not verified, different location
    request = RecommendRequest(
        legal_field="Criminal Defense",
        location="Shanghai",
        user_location=None,
        case_id=None,
        case_description=None,
        limit=5,
    )
    results = await RecommendationService.get_recommendations(session, request)
    # Both Criminal Defense lawyers should be at the top
    criminal_names = {r.name for r in results[:2]}
    assert "Perfect Match" in criminal_names
    assert "Expertise Match" in criminal_names


@pytest.mark.asyncio
async def test_fallback_no_matches(session: AsyncSession, sample_lawyers):
    # No expertise or location match, should still return results
    request = RecommendRequest(
        legal_field="Intellectual Property",
        location="Guangzhou",
        user_location=None,
        case_id=None,
        case_description=None,
        limit=5,
    )
    results = await RecommendationService.get_recommendations(session, request)
    assert len(results) > 0


@pytest.mark.asyncio
async def test_limit_parameter(session: AsyncSession, sample_lawyers):
    request = RecommendRequest(
        legal_field="Criminal Defense",
        location=None,
        user_location=None,
        case_id=None,
        case_description=None,
        limit=2,
    )
    results = await RecommendationService.get_recommendations(session, request)
    assert len(results) == 2
