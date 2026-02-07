import pytest
from httpx import AsyncClient
from app.main import app
from app.models import Feedback, User, Admin, Lawyer
from app.auth_utils import create_access_token
from sqlalchemy import select

@pytest.mark.asyncio
async def test_create_feedback_user(client: AsyncClient, session):
    # Create user
    user = User(email="feedback_user@example.com", name="Test User", hashed_password="hashed_password")
    session.add(user)
    await session.commit()
    await session.refresh(user)
    
    token = create_access_token({"sub": user.email, "role": "user"})
    headers = {"Authorization": f"Bearer {token}"}
    
    response = await client.post("/api/feedback", json={"content": "Great app!", "rating": 5}, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "Great app!"
    assert data["rating"] == 5
    assert data["user_id"] == user.id
    assert data["status"] == "new"

@pytest.mark.asyncio
async def test_create_feedback_lawyer(client: AsyncClient, session):
    # Create lawyer
    lawyer = Lawyer(
        email="feedback_lawyer@example.com", 
        name="Test Lawyer", 
        hashed_password="hashed_password",
        law_firm="Test Firm",
        license_number="123456",
        phone="1234567890",
        specialties=["Civil"]
    )
    session.add(lawyer)
    await session.commit()
    await session.refresh(lawyer)
    
    token = create_access_token({"sub": lawyer.email, "role": "lawyer"})
    headers = {"Authorization": f"Bearer {token}"}
    
    response = await client.post("/api/feedback", json={"content": "Needs more features.", "rating": 4}, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "Needs more features."
    assert data["lawyer_id"] == lawyer.id

@pytest.mark.asyncio
async def test_create_feedback_unauthorized(client: AsyncClient):
    response = await client.post("/api/feedback", json={"content": "Anon feedback"})
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_feedback_validation_error(client: AsyncClient, session):
    user = User(email="feedback_user_invalid@example.com", name="Test User", hashed_password="hashed_password")
    session.add(user)
    await session.commit()
    await session.refresh(user)
    
    token = create_access_token({"sub": user.email, "role": "user"})
    headers = {"Authorization": f"Bearer {token}"}
    
    # Content too short
    response = await client.post("/api/feedback", json={"content": "Short"}, headers=headers)
    assert response.status_code == 422
    
    # Rating out of range
    response = await client.post("/api/feedback", json={"content": "Valid content length here.", "rating": 6}, headers=headers)
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_get_feedback_admin(client: AsyncClient, session):
    # Create admin
    admin = Admin(email="feedback_admin@example.com", name="Admin", hashed_password="hashed_password")
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    
    # Create some feedback
    fb1 = Feedback(content="Feedback 1", rating=5)
    fb2 = Feedback(content="Feedback 2", rating=3)
    session.add_all([fb1, fb2])
    await session.commit()
    
    # Refresh admin again because the previous commit expired it
    await session.refresh(admin)
    
    token = create_access_token({"sub": admin.email, "role": "admin"})
    headers = {"Authorization": f"Bearer {token}"}
    
    response = await client.get("/api/feedback/admin", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 2
    assert len(data["items"]) >= 2

@pytest.mark.asyncio
async def test_get_feedback_forbidden(client: AsyncClient, session):
    user = User(email="feedback_user_forbidden@example.com", name="Test User", hashed_password="hashed_password")
    session.add(user)
    await session.commit()
    await session.refresh(user)
    
    token = create_access_token({"sub": user.email, "role": "user"})
    headers = {"Authorization": f"Bearer {token}"}
    
    response = await client.get("/api/feedback/admin", headers=headers)
    assert response.status_code == 403
