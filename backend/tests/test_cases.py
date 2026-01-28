
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_case(client: AsyncClient):
    # Register and login
    await client.post(
        "/api/auth/register",
        json={"email": "case_user@example.com", "password": "password123", "name": "Case User"},
    )
    login_res = await client.post(
        "/api/auth/login",
        json={"email": "case_user@example.com", "password": "password123"},
    )
    token = login_res.json()["session"]["access_token"]
    
    # Create case
    case_data = {
        "conversation": [{"role": "user", "content": "Hello"}],
        "evidence": [],
        "status": "draft"
    }
    response = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json=case_data,
    )
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert "id" in response.json()

@pytest.mark.asyncio
async def test_get_cases(client: AsyncClient):
    # Register, login, create case
    await client.post(
        "/api/auth/register",
        json={"email": "list_cases@example.com", "password": "password123", "name": "List Cases User"},
    )
    login_res = await client.post(
        "/api/auth/login",
        json={"email": "list_cases@example.com", "password": "password123"},
    )
    token = login_res.json()["session"]["access_token"]
    
    # Create a case
    await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation": [], "evidence": [], "status": "draft"},
    )
    
    # Get cases
    response = await client.get(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["cases"]) == 1
    assert data["cases"][0]["user_id"] is not None

@pytest.mark.asyncio
async def test_delete_case(client: AsyncClient):
    # Register, login, create case
    await client.post(
        "/api/auth/register",
        json={"email": "delete_case@example.com", "password": "password123", "name": "Delete Case User"},
    )
    login_res = await client.post(
        "/api/auth/login",
        json={"email": "delete_case@example.com", "password": "password123"},
    )
    token = login_res.json()["session"]["access_token"]
    
    create_res = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation": [], "evidence": [], "status": "draft"},
    )
    case_id = create_res.json()["id"]
    
    # Delete case
    response = await client.delete(
        f"/api/cases/{case_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["success"] is True
    
    # Verify deletion
    list_res = await client.get(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert len(list_res.json()["cases"]) == 0
