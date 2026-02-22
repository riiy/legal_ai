import pytest
import pytest_asyncio
from httpx import AsyncClient

from app.auth_utils import get_password_hash
from app.models import Admin, Case, User


@pytest_asyncio.fixture
async def admin_user(session):
    admin = Admin(email="admin@test.com", name="Test Admin", hashed_password=get_password_hash("admin123"))
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    return admin


@pytest_asyncio.fixture
async def test_users(session):
    u1 = User(email="user1@test.com", name="User One", hashed_password=get_password_hash("pw"), is_email_verified=True)
    u2 = User(email="user2@test.com", name="User Two", hashed_password=get_password_hash("pw"), is_email_verified=False)
    session.add_all([u1, u2])
    await session.flush()

    # Add a case for u1
    c1 = Case(user_id=u1.id, status="active")
    session.add(c1)
    await session.commit()
    await session.refresh(u1)
    await session.refresh(u2)
    return [u1, u2]


@pytest.mark.asyncio
async def test_list_users_as_admin(client: AsyncClient, admin_user, test_users):
    login_res = await client.post("/api/admin/auth/login", json={"email": "admin@test.com", "password": "admin123"})
    token = login_res.json()["session"]["access_token"]

    response = await client.get("/api/admin/users", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert "users" in data
    assert data["total"] >= 2
    assert len(data["users"]) >= 2


@pytest.mark.asyncio
async def test_list_users_search(client: AsyncClient, admin_user, test_users):
    login_res = await client.post("/api/admin/auth/login", json={"email": "admin@test.com", "password": "admin123"})
    token = login_res.json()["session"]["access_token"]

    response = await client.get("/api/admin/users?search=user1", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["users"][0]["email"] == "user1@test.com"
    assert data["users"][0]["case_count"] == 1


@pytest.mark.asyncio
async def test_get_user_detail(client: AsyncClient, admin_user, test_users):
    login_res = await client.post("/api/admin/auth/login", json={"email": "admin@test.com", "password": "admin123"})
    token = login_res.json()["session"]["access_token"]

    user_id = test_users[0].id
    response = await client.get(f"/api/admin/users/{user_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "user1@test.com"
    assert data["case_count"] == 1


@pytest.mark.asyncio
async def test_get_user_detail_not_found(client: AsyncClient, admin_user):
    login_res = await client.post("/api/admin/auth/login", json={"email": "admin@test.com", "password": "admin123"})
    token = login_res.json()["session"]["access_token"]

    response = await client.get("/api/admin/users/fake-id", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_users_unauthorized(client: AsyncClient):
    response = await client.get("/api/admin/users")
    assert response.status_code == 401
