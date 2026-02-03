
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import LawyerLead, User, Lawyer, Case
from sqlalchemy import select

@pytest.mark.asyncio
async def test_lawyer_lead_model_exists(session: AsyncSession):
    # This test will fail during collection or execution if LawyerLead is not defined in app.models
    assert LawyerLead is not None

@pytest.mark.asyncio
async def test_create_lawyer_lead(session: AsyncSession):
    # Create a user
    user = User(email="user@example.com", name="User", hashed_password="pw")
    session.add(user)
    await session.commit()
    await session.refresh(user)
    user_id = user.id

    # Create a lawyer
    lawyer = Lawyer(
        email="lawyer@example.com", 
        name="Lawyer", 
        hashed_password="pw", 
        law_firm="Firm", 
        license_number="123", 
        phone="123", 
        specialties=["Civil"]
    )
    session.add(lawyer)
    await session.commit()
    await session.refresh(lawyer)
    lawyer_id = lawyer.id

    # Create a case
    case = Case(user_id=user_id, conversation=[])
    session.add(case)
    await session.commit()
    await session.refresh(case)
    case_id = case.id

    # Try to create a LawyerLead
    lead = LawyerLead(
        case_id=case_id,
        lawyer_id=lawyer_id,
        user_id=user_id,
        status="new"
    )
    session.add(lead)
    await session.commit()
    await session.refresh(lead)

    # Verify
    result = await session.execute(select(LawyerLead).where(LawyerLead.id == lead.id))
    db_lead = result.scalar_one()
    assert db_lead.case_id == case_id
    assert db_lead.lawyer_id == lawyer_id
    assert db_lead.user_id == user_id
    assert db_lead.status == "new"
    assert db_lead.created_at is not None
