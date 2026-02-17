import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Case, Lawyer, LawyerLead, User  # type: ignore[import-not-found]
from app.services.lead_service import LeadService  # type: ignore[import-not-found]
from app.services.point_service import point_service  # type: ignore[import-not-found]


@pytest.fixture
def lead_service():
    return LeadService()


@pytest.mark.asyncio
async def test_create_lead(session: AsyncSession, lead_service: LeadService):
    # Setup
    user = User(email="user@example.com", name="User", hashed_password="pw")
    lawyer = Lawyer(
        email="lawyer@example.com",
        name="Lawyer",
        hashed_password="pw",
        law_firm="Firm",
        license_number="123",
        phone="123",
        specialties=["Civil"],
    )
    session.add(user)
    session.add(lawyer)
    await session.commit()
    await session.refresh(user)
    await session.refresh(lawyer)
    user_id = user.id
    lawyer_id = lawyer.id

    case = Case(user_id=user_id, conversation=[])
    session.add(case)
    await session.commit()
    await session.refresh(case)
    case_id = case.id

    # Action
    lead = await lead_service.create_lead(db=session, case_id=case_id, lawyer_id=lawyer_id, user_id=user_id)

    # Verify
    assert lead.id is not None
    assert lead.status == "new"

    # Verify DB
    result = await session.execute(select(LawyerLead).where(LawyerLead.id == lead.id))
    db_lead = result.scalar_one()
    assert db_lead.lawyer_id == lawyer_id


@pytest.mark.asyncio
async def test_get_lawyer_leads(session: AsyncSession, lead_service: LeadService):
    # Setup
    user = User(email="u2@example.com", name="U2", hashed_password="pw")
    lawyer = Lawyer(
        email="l2@example.com",
        name="L2",
        hashed_password="pw",
        law_firm="F2",
        license_number="456",
        phone="456",
        specialties=["Civil"],
    )
    session.add(user)
    session.add(lawyer)
    await session.commit()
    await session.refresh(user)
    await session.refresh(lawyer)
    user_id = user.id
    lawyer_id = lawyer.id

    case = Case(user_id=user_id, conversation=[])
    session.add(case)
    await session.commit()
    await session.refresh(case)
    case_id = case.id

    await lead_service.create_lead(db=session, case_id=case_id, lawyer_id=lawyer_id, user_id=user_id)

    # Action
    leads = await lead_service.get_lawyer_leads(db=session, lawyer_id=lawyer_id)

    # Verify
    assert len(leads) == 1
    assert leads[0].lawyer_id == lawyer_id


@pytest.mark.asyncio
async def test_process_free_unlock(session: AsyncSession, lead_service: LeadService):
    # Setup
    user = User(email="u3@example.com", name="U3", hashed_password="pw")
    lawyer = Lawyer(
        email="l3@example.com",
        name="L3",
        hashed_password="pw",
        law_firm="F3",
        license_number="789",
        phone="789",
        specialties=["Civil"],
    )
    session.add(user)
    session.add(lawyer)
    await session.commit()
    await session.refresh(user)
    await session.refresh(lawyer)
    user_id = user.id
    lawyer_id = lawyer.id

    # Create lawyer point account
    await point_service.create_lawyer_account(lawyer_id=lawyer_id, db=session, initial_points=100)
    await session.commit()

    case = Case(user_id=user_id, conversation=[])
    session.add(case)
    await session.commit()
    await session.refresh(case)
    case_id = case.id

    lead = await lead_service.create_lead(db=session, case_id=case_id, lawyer_id=lawyer_id, user_id=user_id)
    lead_id = lead.id

    # Action
    success, message = await lead_service.process_free_unlock(db=session, lead_id=lead_id, lawyer_id=lawyer_id)

    # Verify
    assert success is True

    # Verify Lead status
    result = await session.execute(select(LawyerLead).where(LawyerLead.id == lead_id))
    db_lead = result.scalar_one()
    assert db_lead.status == "unlocked"

    # Verify LawyerCaseAccess
    from app.models.point import LawyerCaseAccess

    result = await session.execute(
        select(LawyerCaseAccess).where(LawyerCaseAccess.case_id == case_id, LawyerCaseAccess.lawyer_id == lawyer_id)
    )
    access = result.scalar_one()
    assert access.detail_unlocked is True  # type: ignore[attr-defined]
    assert access.contact_unlocked is True  # type: ignore[attr-defined]

    # Verify balance unchanged
    balance = await point_service.get_lawyer_balance(lawyer_id=lawyer_id, db=session)
    assert balance == 100

    # Verify transaction record exists
    from app.models.point import PointTransaction

    result = await session.execute(
        select(PointTransaction).where(PointTransaction.account_id == lawyer_id, PointTransaction.amount == 0)
    )
    transactions = result.scalars().all()
    assert len(transactions) == 2  # one for detail, one for contact
