import pytest
import pytest_asyncio
from httpx import AsyncClient

from app.auth_utils import get_password_hash
from app.models import Admin, Case, Lawyer, LawyerPointAccount, User, UserPointAccount


@pytest_asyncio.fixture
async def admin_user(session):
    admin = Admin(email="admin_stats@test.com", name="Admin Stats", hashed_password=get_password_hash("admin123"))
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    return admin


@pytest_asyncio.fixture
async def stats_data(session):
    u1 = User(email="stats1@test.com", name="User 1", hashed_password=get_password_hash("pw"), is_email_verified=True)
    u2 = User(email="stats2@test.com", name="User 2", hashed_password=get_password_hash("pw"), is_email_verified=False)
    session.add_all([u1, u2])
    await session.flush()

    l1 = Lawyer(
        email="lawyers1@test.com",
        name="Lawyer 1",
        hashed_password=get_password_hash("pw"),
        verified=True,
        law_firm="Test Firm",
        license_number="12345",
        specialties=["Civil"],
        phone="12345678",
    )
    session.add(l1)
    await session.flush()

    c1 = Case(user_id=u1.id, status="analyzed", is_deleted=False)
    c2 = Case(user_id=u2.id, status="draft", is_deleted=False)
    session.add_all([c1, c2])
    await session.flush()

    up1 = UserPointAccount(user_id=u1.id, balance=100, total_earned=150, total_spent=50)
    lp1 = LawyerPointAccount(lawyer_id=l1.id, balance=200, total_earned=200, total_spent=0)
    session.add_all([up1, lp1])

    await session.commit()
    return u1, u2, l1, c1, c2, up1, lp1


@pytest.mark.asyncio
async def test_get_admin_stats(client: AsyncClient, admin_user, stats_data):
    login_res = await client.post(
        "/api/admin/auth/login", json={"email": "admin_stats@test.com", "password": "admin123"}
    )
    assert login_res.status_code == 200, login_res.text
    token = login_res.json()["session"]["access_token"]

    response = await client.get("/api/admin/stats", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, response.text
    data = response.json()

    # Check Users
    assert data["users"]["total"] >= 2
    assert data["users"]["verified"] >= 1
    assert data["users"]["unverified"] >= 1

    # Check Lawyers
    assert data["lawyers"]["total"] >= 1
    assert data["lawyers"]["verified"] >= 1

    # Check Cases
    assert data["cases"]["total"] >= 2
    assert data["cases"]["draft"] >= 1
    assert data["cases"]["analyzed"] >= 1

    # Check Points
    assert data["points"]["total_issued"] >= 350
    assert data["points"]["total_spent"] >= 50
    assert data["points"]["circulating"] >= 300


@pytest.mark.asyncio
async def test_get_admin_stats_unauthorized(client: AsyncClient):
    response = await client.get("/api/admin/stats")
    assert response.status_code == 401
