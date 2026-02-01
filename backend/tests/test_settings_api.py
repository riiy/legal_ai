import pytest
from app.services.settings_service import SettingsService
from app.auth_utils import create_access_token

from app.models import Admin

@pytest.mark.asyncio
async def test_get_settings_api(client, session):
    # 0. Create Admin User
    admin = Admin(email="admin@example.com", name="Admin", hashed_password="hashed_secret")
    session.add(admin)
    await session.commit()

    # 1. Setup Admin Token
    admin_token = create_access_token(data={"sub": "admin@example.com", "role": "admin"})
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # 2. Seed some settings via service (since test DB is empty/fresh)
    await SettingsService.set_setting(session, "api_test_key", 123)

    # 3. Call API
    response = await client.get("/api/admin/settings", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    # Check if "api_test_key" is in response
    found = False
    for item in data:
        if item["key"] == "api_test_key":
            assert item["value"] == "123" # Returns as string by default model? 
            # Wait, schemas defines value as Any, but DB stores as string.
            # Service _cast_value converts it. 
            # In API response, pydantic SystemSettingResponse has `value: Any`.
            # If the service returns a SystemSetting object, `value` is a string from DB.
            # If `SettingsService.get_all_settings` returns SystemSetting objects, then `.value` is string.
            # We might want the API to return the casted value?
            # Current implementation of `get_all_settings` returns DB objects directly.
            # So `value` is string "123".
            assert item["type"] == "int"
            found = True
            break
    assert found

@pytest.mark.asyncio
async def test_update_settings_api(client, session):
    admin = Admin(email="admin@example.com", name="Admin", hashed_password="hashed_secret")
    session.add(admin)
    await session.commit()

    admin_token = create_access_token(data={"sub": "admin@example.com", "role": "admin"})
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    payload = {
        "settings": [
            {"key": "update_test_key", "value": 456, "description": "Updated via API"}
        ]
    }
    
    response = await client.put("/api/admin/settings", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data[0]["key"] == "update_test_key"
    assert data[0]["value"] == "456" # DB stores string
    
    # Verify via Service
    val = await SettingsService.get_setting("update_test_key", db=session)
    assert val == 456

@pytest.mark.asyncio
async def test_get_logs_api(client, session):
    admin = Admin(email="admin@example.com", name="Admin", hashed_password="hashed_secret")
    session.add(admin)
    await session.commit()
    
    admin_token = create_access_token(data={"sub": "admin@example.com", "role": "admin"})
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Create an update to generate log
    payload = {
        "settings": [
            {"key": "log_test_key", "value": 789}
        ]
    }
    await client.put("/api/admin/settings", json=payload, headers=headers)
    
    response = await client.get("/api/admin/settings/logs", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["key"] == "log_test_key"
