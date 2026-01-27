
import pytest
import pytest_asyncio
from httpx import AsyncClient
from app.auth_utils import get_password_hash
from app.models import Admin, Lawyer

@pytest_asyncio.fixture
async def admin_user(session):
    """Create a test admin user"""
    admin = Admin(
        email="admin@test.com",
        name="Test Admin",
        hashed_password=get_password_hash("admin123")
    )
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    return admin

@pytest_asyncio.fixture
async def test_lawyer(session):
    """Create a test lawyer"""
    lawyer = Lawyer(
        email="testlawyer@example.com",
        name="Test Lawyer",
        hashed_password=get_password_hash("password123"),
        law_firm="Test Firm",
        license_number="12345",
        specialties=["Family Law"],
        phone="555-1234",
        verified=False
    )
    session.add(lawyer)
    await session.commit()
    await session.refresh(lawyer)
    return lawyer

@pytest.mark.asyncio
async def test_admin_login_success(client: AsyncClient, admin_user):
    response = await client.post(
        "/api/admin/auth/login",
        json={"email": "admin@test.com", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["admin"]["email"] == "admin@test.com"
    assert "access_token" in data["session"]

@pytest.mark.asyncio
async def test_admin_login_wrong_password(client: AsyncClient, admin_user):
    response = await client.post(
        "/api/admin/auth/login",
        json={"email": "admin@test.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_admin_login_nonexistent(client: AsyncClient):
    response = await client.post(
        "/api/admin/auth/login",
        json={"email": "nonexistent@test.com", "password": "admin123"}
    )
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_list_lawyers_requires_auth(client: AsyncClient):
    response = await client.get("/api/admin/lawyers")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_list_lawyers(client: AsyncClient, admin_user, test_lawyer):
    # Login as admin
    login_res = await client.post(
        "/api/admin/auth/login",
        json={"email": "admin@test.com", "password": "admin123"}
    )
    token = login_res.json()["session"]["access_token"]
    
    # List lawyers
    response = await client.get(
        "/api/admin/lawyers",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "lawyers" in data
    assert data["total"] >= 1
    assert data["page"] == 1

@pytest.mark.asyncio
async def test_verify_lawyer(client: AsyncClient, admin_user, test_lawyer):
    # Login as admin
    login_res = await client.post(
        "/api/admin/auth/login",
        json={"email": "admin@test.com", "password": "admin123"}
    )
    token = login_res.json()["session"]["access_token"]
    
    # Verify lawyer
    response = await client.put(
        f"/api/admin/lawyers/{test_lawyer.id}/verify",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["verified"] == True

@pytest.mark.asyncio
async def test_unverify_lawyer(client: AsyncClient, admin_user, test_lawyer):
    # Login as admin
    login_res = await client.post(
        "/api/admin/auth/login",
        json={"email": "admin@test.com", "password": "admin123"}
    )
    token = login_res.json()["session"]["access_token"]
    
    # First verify
    await client.put(
        f"/api/admin/lawyers/{test_lawyer.id}/verify",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Then unverify
    response = await client.put(
        f"/api/admin/lawyers/{test_lawyer.id}/unverify",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["verified"] == False

@pytest.mark.asyncio
async def test_get_lawyer_detail(client: AsyncClient, admin_user, test_lawyer):
    # Login as admin
    login_res = await client.post(
        "/api/admin/auth/login",
        json={"email": "admin@test.com", "password": "admin123"}
    )
    token = login_res.json()["session"]["access_token"]
    
    # Get lawyer detail
    response = await client.get(
        f"/api/admin/lawyers/{test_lawyer.id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "testlawyer@example.com"
    assert data["lawFirm"] == "Test Firm"

@pytest.mark.asyncio
async def test_verify_nonexistent_lawyer(client: AsyncClient, admin_user):
    # Login as admin
    login_res = await client.post(
        "/api/admin/auth/login",
        json={"email": "admin@test.com", "password": "admin123"}
    )
    token = login_res.json()["session"]["access_token"]
    
    # Try to verify nonexistent lawyer
    response = await client.put(
        "/api/admin/lawyers/nonexistent-id/verify",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 404

