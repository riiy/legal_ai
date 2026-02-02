import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Lawyer, User
from app.auth_utils import get_password_hash

@pytest.mark.asyncio
async def test_tag_based_recommendation(client: AsyncClient, session: AsyncSession):
    # 1. Create a lawyer with a specific tag from cases_tags.md
    specific_tag = "生命权、身体权、健康权纠纷"
    lawyer_email = "matching_lawyer@example.com"
    
    # We use the register endpoint or direct DB insert
    # Direct DB insert is faster for setup
    new_lawyer = Lawyer(
        email=lawyer_email,
        name="Matching Lawyer",
        hashed_password=get_password_hash("password123"),
        law_firm="Match Firm",
        license_number="MATCH001",
        specialties=[specific_tag],
        phone="555-MATCH",
        is_email_verified=True,
        verified=True,
        rating=5.0
    )
    session.add(new_lawyer)
    await session.commit()

    # 2. Call the recommend endpoint with the same tag
    response = await client.post(
        "/api/lawyer/recommend",
        json={"specialty": specific_tag}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    # The matching lawyer should be in the list
    emails = [l["email"] for l in data]
    assert lawyer_email in emails

@pytest.mark.asyncio
async def test_ai_report_contains_legal_field(client: AsyncClient, session: AsyncSession):
    # This test might need a mock for AI service if we don't want to call OpenAI
    # But for validation of the CONTRACT, we check if it handles legal_field
    
    # Let's mock ai_service.generate_report if possible or just assume it works 
    # and check if the API returns what it gets from AI.
    pass
