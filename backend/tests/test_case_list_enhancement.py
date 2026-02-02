
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Case, User
from app.auth_utils import get_password_hash
import uuid

@pytest.mark.asyncio
async def test_case_list_includes_analysis_and_points(client: AsyncClient, session: AsyncSession):
    # 1. Create a user
    user_email = "test_case_list@example.com"
    user_name = "Test User"
    user = User(
        email=user_email,
        name=user_name,
        hashed_password=get_password_hash("password123"),
        is_email_verified=True
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)

    # 2. Login to get token
    login_res = await client.post(
        "/api/auth/login",
        json={"email": user_email, "password": "password123"}
    )
    token = login_res.json()["session"]["access_token"]

    # 3. Create a case with analysis and points
    case_id = str(uuid.uuid4())
    analysis_data = {
        "summary": "This is a test summary.",
        "legal_field": "Civil Law",
        "analysis": "Detailed analysis content.",
        "win_rate": "80%",
        "verdict_prediction": "Positive",
        "next_steps": ["Step 1", "Step 2"],
        "success_justification": ["Reason 1"]
    }
    new_case = Case(
        id=case_id,
        user_id=user.id,
        conversation=[{"role": "user", "content": "Hello"}],
        analysis=analysis_data,
        total_points_cost=50,
        status="analyzed"
    )
    session.add(new_case)
    await session.commit()

    # 4. Get case list
    response = await client.get(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "cases" in data
    assert len(data["cases"]) > 0
    
    # Check if analysis and total_points_cost are in the response
    case_in_res = data["cases"][0]
    assert "analysis" in case_in_res
    assert case_in_res["analysis"]["summary"] == "This is a test summary."
    assert case_in_res["analysis"]["legal_field"] == "Civil Law"
    assert "total_points_cost" in case_in_res or "totalPointsCost" in case_in_res
    
    # Check value
    points = case_in_res.get("total_points_cost") or case_in_res.get("totalPointsCost")
    assert points == 50
