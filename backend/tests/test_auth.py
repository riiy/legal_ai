
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    response = await client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "password123", "name": "Test User"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["email"] == "test@example.com"
    assert "access_token" in data["session"]

@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    # First registration
    await client.post(
        "/api/auth/register",
        json={"email": "duplicate@example.com", "password": "password123", "name": "User 1"},
    )
    # Duplicate registration
    response = await client.post(
        "/api/auth/register",
        json={"email": "duplicate@example.com", "password": "password123", "name": "User 2"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "该邮箱已被注册"

@pytest.mark.asyncio
async def test_login_user(client: AsyncClient, session: AsyncSession):
    # Register first
    await client.post(
        "/api/auth/register",
        json={"email": "login@example.com", "password": "password123", "name": "Login User"},
    )
    
    # Manually verify email in DB
    from app.models import User
    from sqlalchemy import select
    result = await session.execute(select(User).where(User.email == "login@example.com"))
    user = result.scalar_one()
    user.is_email_verified = True
    await session.commit()

    # Login
    response = await client.post(
        "/api/auth/login",
        json={"email": "login@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["email"] == "login@example.com"
    assert "access_token" in data["session"]

@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    response = await client.post(
        "/api/auth/login",
        json={"email": "nonexistent@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    
@pytest.mark.asyncio
async def test_read_users_me(client: AsyncClient):
    # Register and get token
    register_res = await client.post(
        "/api/auth/register",
        json={"email": "me@example.com", "password": "password123", "name": "Me User"},
    )
    token = register_res.json()["session"]["access_token"]
    
    # Get me
    response = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "me@example.com"

@pytest.mark.asyncio
async def test_read_users_me_unauthorized(client: AsyncClient):
    response = await client.get("/api/auth/me")
    assert response.status_code == 401
