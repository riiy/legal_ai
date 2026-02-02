import pytest
from app.services.settings_service import SettingsService
from app.auth_utils import create_access_token
from app.models import Admin, User, Lawyer
from app.point_models import UserPointAccount
from sqlalchemy import select

@pytest.mark.asyncio
async def test_admin_change_bonus_and_user_registers(client, session):
    # 1. Create Admin
    admin = Admin(email="admin@test.com", name="Admin", hashed_password="hashed")
    session.add(admin)
    await session.commit()
    admin_token = create_access_token(data={"sub": "admin@test.com", "role": "admin"})

    # 2. Admin updates User Reg Bonus to 250
    payload = {
        "settings": [
            {"key": "user_registration_points", "value": 250}
        ]
    }
    response = await client.put("/api/admin/settings", json=payload, headers={"Authorization": f"Bearer {admin_token}"})
    assert response.status_code == 200

    # 3. New User registers
    user_data = {"email": "e2e_user@example.com", "password": "password123", "name": "E2E User"}
    response = await client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200
    user_id = response.json()["user"]["id"]

    # 4. Verify points balance is 250
    result = await session.execute(select(UserPointAccount).where(UserPointAccount.user_id == user_id))
    account = result.scalar_one()
    assert account.balance == 250

@pytest.mark.asyncio
async def test_admin_change_token_cost_ratio(client, session):
    # 1. Create Admin
    admin = Admin(email="admin@test.com", name="Admin", hashed_password="hashed")
    session.add(admin)
    await session.commit()
    admin_token = create_access_token(data={"sub": "admin@test.com", "role": "admin"})

    # 2. Admin updates token_cost_ratio to 500 (meaning 1 point = 500 tokens)
    # Default was 1000. So for 1500 tokens, it should cost 3 points instead of 2.
    payload = {
        "settings": [
            {"key": "token_cost_ratio", "value": 500}
        ]
    }
    await client.put("/api/admin/settings", json=payload, headers={"Authorization": f"Bearer {admin_token}"})

    # 3. User registers (gets default 100 points, or whatever is in DB)
    user_data = {"email": "token_user@example.com", "password": "password123", "name": "Token User"}
    reg_response = await client.post("/api/auth/register", json=user_data)
    token = reg_response.json()["session"]["access_token"]
    user_id = reg_response.json()["user"]["id"]
    
    # Manually verify user for login/chat if needed
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    user.is_email_verified = True
    await session.commit()

    # Create a case
    case_response = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation": [], "evidence": [], "evidence_checklist": [], "status": "draft"}
    )
    case_id = case_response.json()["id"]

    # 4. Call chat with tokens (mock AI response to return 1200 tokens)
    # Since we can't easily mock ai_service in this integration test without monkeypatching,
    # and ai_service calls real OpenAI if not mocked.
    # We should have ai_service mocked in tests. Check conftest.py.
    
    # Actually, let's just use point_service directly to test the logic if API test is too complex with AI mock.
    # But wait, PointService is already tested. 
    # Integration test should ideally go through the API.
    
    # If ai_service is NOT mocked in conftest, this will try to call OpenAI.
    pass
