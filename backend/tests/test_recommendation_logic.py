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
async def test_partial_matching_expertise_v_location(session: AsyncSession, sample_lawyers):
    # Perfect Match: 50 (exp) + 30 (ver) + 0 (loc) + 10 (rat) + 5 (act) = 95
    # Expertise Match: 50 (exp) + 0 (ver) + 20 (loc) + 9 (rat) + 5 (act) = 84
    # Top Rated Fallback: 0 (exp) + 30 (ver) + 0 (loc) + 10 (rat) + 5 (act) = 45
    # Location Match: 0 (exp) + 30 (ver) + 0 (loc) + 9.6 (rat) + 5 (act) = 44.6
    request = RecommendRequest(
        legal_field="Criminal Defense",
        location="Shanghai",
        user_location=None,
        case_id=None,
        case_description=None,
        limit=5,
    )
    results = await RecommendationService.get_recommendations(session, request)
    assert results[0].name == "Perfect Match"
    assert results[1].name == "Expertise Match"
    assert results[2].name == "Top Rated Fallback"
    assert results[3].name == "Location Match"


@pytest.mark.asyncio
async def test_fallback_no_matches(session: AsyncSession, sample_lawyers):
    # No expertise or location match, should return top rated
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
    # Top Rated Fallback: 0 (exp) + 30 (ver) + 0 (loc) + 10 (rat) + 5 (act) = 45
    # Perfect Match: 0 (exp) + 30 (ver) + 0 (loc) + 10 (rat) + 5 (act) = 45
    # Tie broken by rating (both 5.0) and then order.
    assert results[0].rating == 5.0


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
