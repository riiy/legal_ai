import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Lawyer  # type: ignore[import-not-found]
from tests.auth_helper import register_and_login  # type: ignore[import-not-found]


async def register_and_login_lawyer(client: AsyncClient, session: AsyncSession, email: str, password: str):
    await client.post(
        "/api/lawyer/auth/register",
        json={
            "email": email,
            "password": password,
            "name": "Test Lawyer",
            "lawFirm": "Test Firm",
            "licenseNumber": "123",
            "phone": "555-1234",
            "specialties": ["Family Law"],
        },
    )
    result = await session.execute(select(Lawyer).where(Lawyer.email == email))
    lawyer = result.scalars().first()
    if lawyer:
        lawyer.is_email_verified = True
        lawyer.verified = True
        await session.commit()

    login_res = await client.post(
        "/api/lawyer/auth/login",
        json={"email": email, "password": password},
    )
    return login_res.json()["session"]["access_token"]


@pytest.mark.asyncio
async def test_create_lead_api(client: AsyncClient, session: AsyncSession):
    user_token = await register_and_login(client, session, "u1@example.com", "pw123", "User")

    # Register a lawyer (don't need to login yet)
    await client.post(
        "/api/lawyer/auth/register",
        json={
            "email": "l1@example.com",
            "password": "pw",
            "name": "Lawyer 1",
            "lawFirm": "Firm",
            "licenseNumber": "1",
            "phone": "1",
            "specialties": ["Family Law"],
        },
    )
    result = await session.execute(select(Lawyer).where(Lawyer.email == "l1@example.com"))
    lawyer = result.scalars().first()
    assert lawyer is not None
    lawyer_id = lawyer.id

    # Create a case for user
    case_res = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"conversation": [{"role": "user", "content": "First message"}]},
    )
    case_id = case_res.json()["id"]

    # Action: Create lead
    response = await client.post(
        "/api/lawyer/leads/create",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"case_id": case_id, "lawyer_id": lawyer_id},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "new"


@pytest.mark.asyncio
async def test_lawyer_get_leads_api(client: AsyncClient, session: AsyncSession):
    lawyer_token = await register_and_login_lawyer(client, session, "l2@example.com", "pw")

    # Just check it returns a list
    response = await client.get("/api/lawyer/leads", headers={"Authorization": f"Bearer {lawyer_token}"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_lawyer_unlock_lead_api(client: AsyncClient, session: AsyncSession):
    user_token = await register_and_login(client, session, "u3@example.com", "pw", "U3")
    lawyer_token = await register_and_login_lawyer(client, session, "l3@example.com", "pw")

    # Get lawyer ID
    result = await session.execute(select(Lawyer).where(Lawyer.email == "l3@example.com"))
    lawyer = result.scalars().first()
    assert lawyer is not None
    lawyer_id = lawyer.id

    # Create case and lead
    case_res = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"conversation": [{"role": "user", "content": "msg"}]},
    )
    case_id = case_res.json()["id"]

    create_lead_res = await client.post(
        "/api/lawyer/leads/create",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"case_id": case_id, "lawyer_id": lawyer_id},
    )
    lead_id = create_lead_res.json()["id"]

    # Action: Unlock
    unlock_res = await client.post(
        f"/api/lawyer/leads/{lead_id}/unlock", headers={"Authorization": f"Bearer {lawyer_token}"}
    )
    assert unlock_res.status_code == 200
    assert unlock_res.json()["success"] is True

    # Action: Access case detail (should be free now)
    detail_res = await client.get(f"/api/lawyer/cases/{case_id}", headers={"Authorization": f"Bearer {lawyer_token}"})
    assert detail_res.status_code == 200
    assert "user_contact" in detail_res.json()
    assert detail_res.json()["user_contact"] is not None
