import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth_utils import get_password_hash
from app.models import Case, Lawyer
from tests.auth_helper import register_and_login


@pytest.mark.asyncio
async def test_user_dashboard_api_win_rate(client: AsyncClient, session: AsyncSession):
    # User register and login
    token = await register_and_login(client, session, "dashboard_user@example.com", "password123", "Dashboard User")

    # Create an analyzed case
    user_result = await session.execute(select(User).where(User.email == "dashboard_user@example.com"))
    user = user_result.scalars().first()
    assert user is not None

    case = Case(
        user_id=user.id,
        status="analyzed",
        win_rate=75,
        analysis={"summary": "test"},
    )
    session.add(case)
    await session.commit()
    await session.refresh(case)

    # GET /api/cases
    response = await client.get("/api/cases", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    cases = response.json()["cases"]
    assert any(c["win_rate"] == 75 for c in cases)

    # GET /api/cases/{id}
    response = await client.get(f"/api/cases/{case.id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["win_rate"] == 75


from sqlalchemy import select

from app.models import User


@pytest.mark.asyncio
async def test_lawyer_marketplace_api_win_rate(client: AsyncClient, session: AsyncSession):
    # Create a user and a case
    user = User(email="client@example.com", name="Client", hashed_password="...")
    session.add(user)
    await session.flush()

    case = Case(user_id=user.id, status="analyzed", win_rate=88, total_points_cost=100)
    session.add(case)

    # Create and verify a lawyer
    hashed_pwd = get_password_hash("password123")
    lawyer = Lawyer(
        email="lawyer@example.com",
        name="Lawyer",
        hashed_password=hashed_pwd,
        law_firm="Firm",
        license_number="123",
        phone="123",
        specialties=[],
        is_email_verified=True,
        verified=True,
    )
    session.add(lawyer)
    await session.commit()

    # Lawyer login
    login_res = await client.post(
        "/api/lawyer/auth/login",
        json={"email": "lawyer@example.com", "password": "password123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["session"]["access_token"]

    # GET /api/lawyer/cases (Marketplace)
    response = await client.get("/api/lawyer/cases", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    summaries = response.json()
    assert any(s["win_rate"] == 88 for s in summaries)
