import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User, Lawyer, IPRateLimit
from sqlalchemy import text
from datetime import datetime, timedelta

@pytest.mark.asyncio
async def test_request_verification_code_success(client: AsyncClient, session: AsyncSession):
    # Register a user first
    user_data = {"email": "test_verify@example.com", "password": "password123", "name": "Test User"}
    await client.post("/api/auth/register", json=user_data)
    
    # Request verification
    response = await client.post("/api/auth/request-verification", json={
        "email": "test_verify@example.com", 
        "role": "user",
        "captchaToken": "test-token"
    })
    assert response.status_code == 200
    assert response.json()["message"] == "验证码已发送"
    
    # Verify code is in DB
    result = await session.execute(text("SELECT email_verification_code FROM users WHERE email='test_verify@example.com'"))
    code = result.scalar()
    assert code is not None
    assert len(code) == 6

@pytest.mark.asyncio
async def test_verify_code_success(client: AsyncClient, session: AsyncSession):
    # Register and get code
    user_data = {"email": "verify_success@example.com", "password": "password123", "name": "Test User"}
    await client.post("/api/auth/register", json=user_data)
    
    # Manually set code in DB for testing
    code = "123456"
    expires = datetime.now() + timedelta(minutes=10)
    await session.execute(text(f"UPDATE users SET email_verification_code='{code}', email_verification_expires_at='{expires}' WHERE email='verify_success@example.com'"))
    await session.commit()
    
    # Verify
    response = await client.post("/api/auth/verify-code", json={
        "email": "verify_success@example.com", 
        "role": "user",
        "code": "123456"
    })
    assert response.status_code == 200
    assert response.json()["message"] == "验证成功"
    
    # Check is_email_verified
    result = await session.execute(text("SELECT is_email_verified FROM users WHERE email='verify_success@example.com'"))
    assert bool(result.scalar()) is True

@pytest.mark.asyncio
async def test_verify_code_expired(client: AsyncClient, session: AsyncSession):
    # Register and get code
    user_data = {"email": "verify_expired@example.com", "password": "password123", "name": "Test User"}
    await client.post("/api/auth/register", json=user_data)
    
    # Manually set expired code in DB
    code = "123456"
    expires = datetime.now() - timedelta(minutes=1)
    await session.execute(text(f"UPDATE users SET email_verification_code='{code}', email_verification_expires_at='{expires}' WHERE email='verify_expired@example.com'"))
    await session.commit()
    
    # Verify
    response = await client.post("/api/auth/verify-code", json={
        "email": "verify_expired@example.com", 
        "role": "user",
        "code": "123456"
    })
    assert response.status_code == 400
    assert response.json()["detail"] == "验证码已过期"

@pytest.mark.asyncio
async def test_resend_rate_limit(client: AsyncClient, session: AsyncSession):
    user_data = {"email": "resend_limit@example.com", "password": "password123", "name": "Test User"}
    await client.post("/api/auth/register", json=user_data)
    
    # First request
    await client.post("/api/auth/request-verification", json={
        "email": "resend_limit@example.com", 
        "role": "user",
        "captchaToken": "test-token"
    })
    
    # Immediate second request should fail
    response = await client.post("/api/auth/request-verification", json={
        "email": "resend_limit@example.com", 
        "role": "user",
        "captchaToken": "test-token"
    })
    assert response.status_code == 429
    assert "请在60秒后再试" in response.json()["detail"]

@pytest.mark.asyncio
async def test_login_requires_verification(client: AsyncClient, session: AsyncSession):
    user_data = {"email": "login_verify@example.com", "password": "password123", "name": "Test User"}
    await client.post("/api/auth/register", json=user_data)
    
    # Try login without verification
    response = await client.post("/api/auth/login", json={"email": "login_verify@example.com", "password": "password123"})
    assert response.status_code == 403
    assert response.json()["detail"] == "请先验证邮箱"

@pytest.mark.asyncio
async def test_request_verification_invalid_captcha(client: AsyncClient, session: AsyncSession):
    user_data = {"email": "invalid_captcha@example.com", "password": "password123", "name": "Test User"}
    await client.post("/api/auth/register", json=user_data)
    
    response = await client.post("/api/auth/request-verification", json={
        "email": "invalid_captcha@example.com", 
        "role": "user",
        "captchaToken": "wrong-token"
    })
    assert response.status_code == 400
    assert response.json()["detail"] == "人机验证失败"