import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Lawyer
from app.services.recommendation_service import RecommendationService
from app.schemas import RecommendRequest
from datetime import datetime, timedelta

@pytest_asyncio.fixture
async def sample_lawyers(session: AsyncSession):
    lawyers = [
        Lawyer(
            email="match@example.com",
            name="Match Expert",
            hashed_password="...",
            law_firm="Firm A",
            license_number="A123",
            phone="123",
            specialties=["Criminal Defense", "Civil Law"],
            verified=True,
            is_email_verified=True,
            rating=4.9,
            win_rate=0.9,
            location="Beijing",
            updated_at=datetime.now()
        ),
        Lawyer(
            email="location@example.com",
            name="Location Match",
            hashed_password="...",
            law_firm="Firm B",
            license_number="B123",
            phone="456",
            specialties=["Family Law"],
            verified=False,
            is_email_verified=True,
            rating=4.0,
            win_rate=0.7,
            location="Beijing",
            updated_at=datetime.now()
        ),
        Lawyer(
            email="high_rating@example.com",
            name="High Rating",
            hashed_password="...",
            law_firm="Firm C",
            license_number="C123",
            phone="789",
            specialties=["Family Law"],
            verified=True,
            is_email_verified=True,
            rating=5.0,
            win_rate=0.95,
            location="Shanghai",
            updated_at=datetime.now()
        )
    ]
    session.add_all(lawyers)
    await session.commit()
    return lawyers

@pytest.mark.asyncio
async def test_recommendation_scoring_logic(session: AsyncSession, sample_lawyers):
    # Test expertise + location + verification
    request = RecommendRequest(
        legal_field="Criminal Defense",
        location="Beijing",
        limit=5
    )
    
    recommendations = await RecommendationService.get_recommendations(session, request)
    
    assert len(recommendations) > 0
    # Match Expert should be first due to expertise + location + verified
    assert recommendations[0].name == "Match Expert"

@pytest.mark.asyncio
async def test_recommendation_fallback(session: AsyncSession, sample_lawyers):
    # Test fallback to top rated when no expertise match
    request = RecommendRequest(
        legal_field="Intellectual Property",
        limit=5
    )
    
    recommendations = await RecommendationService.get_recommendations(session, request)
    
    assert len(recommendations) > 0
    # High Rating should be top despite no expertise match
    assert recommendations[0].name == "High Rating"
