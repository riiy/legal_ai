import pytest
from httpx import AsyncClient
from app.main import app
from app.models import Feedback, User, Admin, Lawyer
from app.auth_utils import create_access_token
from sqlalchemy import select
from sqlalchemy import select
from unittest.mock import patch, AsyncMock
from datetime import datetime



@pytest.mark.asyncio
async def test_create_feedback_user(client: AsyncClient, session):
    # Create user
    user = User(email="feedback_user@example.com", name="Test User", hashed_password="hashed_password")
    session.add(user)
    await session.commit()
    await session.refresh(user)
    
    token = create_access_token({"sub": user.email, "role": "user"})
    headers = {"Authorization": f"Bearer {token}"}
    
    with patch("app.api.feedback.check_rate_limit", new_callable=AsyncMock) as mock_limit, \
         patch("app.api.feedback.feedback_service.create_feedback", new_callable=AsyncMock) as mock_create:
        mock_limit.return_value = True
        mock_create.return_value = Feedback(
            id="test_id",
            user_id=user.id,
            content="Great app!",
            rating=5,
            status="new",
            created_at=datetime.now()
        )
        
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
    
    with patch("app.api.feedback.check_rate_limit", new_callable=AsyncMock) as mock_limit, \
         patch("app.api.feedback.feedback_service.create_feedback", new_callable=AsyncMock) as mock_create:
        mock_limit.return_value = True
        mock_create.return_value = Feedback(
            id="test_id_lawyer",
            lawyer_id=lawyer.id,
            content="Needs more features.",
            rating=4,
            status="new",
            created_at=datetime.now()
        )

        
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

@pytest.mark.asyncio
async def test_update_feedback_status(client: AsyncClient, session):
    # Create admin
    admin = Admin(email="status_admin@example.com", name="Admin", hashed_password="hashed_password")
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    
    token = create_access_token({"sub": admin.email, "role": "admin"})
    headers = {"Authorization": f"Bearer {token}"}
    
    fb_id = "test-uuid-fb"
    
    with patch("app.api.feedback.feedback_service.update_feedback_status", new_callable=AsyncMock) as mock_update:
        mock_update.return_value = Feedback(
            id="fb_id",
            content="To be updated",
            rating=3,
            status="read",
            created_at=datetime.now()
        )

        
        # Update status
        response = await client.patch(f"/api/feedback/{fb_id}/status", json={"status": "read"}, headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "read"


@pytest.mark.asyncio
async def test_get_feedback_filtering(client: AsyncClient, session):
    # Create admin
    admin = Admin(email="filter_admin@example.com", name="Admin", hashed_password="hashed_password")
    session.add(admin)
    
    # Create diverse feedbacks
    fb1 = Feedback(content="New FB", rating=5, status="new")
    fb2 = Feedback(content="Read FB", rating=1, status="read")
    fb3 = Feedback(content="Archived FB", rating=5, status="archived")
    session.add_all([admin, fb1, fb2, fb3])
    await session.commit()
    await session.refresh(admin)
    
    token = create_access_token({"sub": admin.email, "role": "admin"})
    headers = {"Authorization": f"Bearer {token}"}
    
    # Filter by status "new"
    response = await client.get("/api/feedback/admin?status=new", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["content"] == "New FB"
    
    # Filter by rating 5
    response = await client.get("/api/feedback/admin?rating=5", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    
    # Filter by both
    response = await client.get("/api/feedback/admin?status=archived&rating=5", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["content"] == "Archived FB"

@pytest.mark.asyncio
async def test_feedback_rate_limit(client: AsyncClient, session):
    # Create user
    user = User(email="rate_limit_user@example.com", name="Test User", hashed_password="hashed_password")
    session.add(user)
    await session.commit()
    await session.refresh(user)
    
    token = create_access_token({"sub": user.email, "role": "user"})
    headers = {"Authorization": f"Bearer {token}"}
    
    with patch("app.api.feedback.check_rate_limit", new_callable=AsyncMock) as mock_limit, \
         patch("app.api.feedback.feedback_service.create_feedback", new_callable=AsyncMock) as mock_create:
        
        # 5 True, then False
        mock_limit.side_effect = [True] * 5 + [False]
        mock_create.return_value = Feedback(id="id", content="c", rating=5, status="new", created_at=datetime.now())

        
        # Assume limit is 5. Submit 5 times.
        for i in range(5):
            response = await client.post("/api/feedback", json={"content": f"Feedback {i}", "rating": 5}, headers=headers)
            assert response.status_code == 200
            
        # 6th time should fail
        response = await client.post("/api/feedback", json={"content": "Feedback 6", "rating": 5}, headers=headers)
        assert response.status_code == 429
