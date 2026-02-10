
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from tests.auth_helper import register_and_login

@pytest.mark.asyncio
async def test_create_case(client: AsyncClient, session: AsyncSession):
    # Register and login
    token = await register_and_login(client, session, "case_user@example.com", "password123", "Case User")
    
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
async def test_get_cases(client: AsyncClient, session: AsyncSession):
    # Register, login, create case
    token = await register_and_login(client, session, "list_cases@example.com", "password123", "List Cases User")
    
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
async def test_delete_case(client: AsyncClient, session: AsyncSession):
    # Register, login, create case
    token = await register_and_login(client, session, "delete_case@example.com", "password123", "Delete Case User")
    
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

from unittest.mock import patch

@pytest.mark.asyncio
async def test_generate_case_report_win_rate(client: AsyncClient, session: AsyncSession):
    # Register and login
    token = await register_and_login(client, session, "report_user@example.com", "password123", "Report User")
    
    # Create case
    create_res = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation": [{"role": "user", "content": "Help"}], "evidence": [], "status": "draft"},
    )
    case_id = create_res.json()["id"]
    
    mock_report = {
        "summary": "Summary",
        "analysis": "Analysis",
        "win_rate": "85%",
        "verdict_prediction": "Win",
        "next_steps": [],
        "legal_field": "Civil",
        "success_justification": []
    }
    
    with patch("app.api.cases.ai_service.generate_report", return_value=(mock_report, 100)):
        response = await client.post(
            f"/api/cases/{case_id}/report",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        
        # Verify win_rate is stored in DB and returned
        # Get case details
        get_res = await client.get(
            f"/api/cases/{case_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert get_res.json()["win_rate"] == 85
