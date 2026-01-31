import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_case_with_evidence_checklist(client: AsyncClient):
    # Register and get token
    register_res = await client.post(
        "/api/auth/register",
        json={"email": "evidence_user@example.com", "password": "password123", "name": "Evidence User"},
    )
    token = register_res.json()["session"]["access_token"]
    
    # Create case with evidence_checklist
    evidence_checklist = [
        {"item": "Labor Contract", "status": "available"},
        {"item": "Pay Slips", "status": "missing"}
    ]
    
    case_data = {
        "conversation": [{"role": "user", "content": "Hello"}],
        "evidence": [],
        "evidence_checklist": evidence_checklist,
        "status": "draft"
    }
    
    # This should fail if evidence_checklist is not yet supported in the schema
    response = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json=case_data,
    )
    
    # If the API ignores unknown fields, it might pass but not save the data.
    # We need to verify if it is saved.
    if response.status_code == 200:
        case_id = response.json().get("id")
        
        # Get the case and check if evidence_checklist is present
        get_res = await client.get(
            f"/api/cases/{case_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert get_res.status_code == 200
        saved_case = get_res.json()
        
        # This assertion is expected to fail initially
        assert "evidence_checklist" in saved_case
        assert saved_case["evidence_checklist"] == evidence_checklist
    else:
        # If schema validation fails, it might return 422
        assert response.status_code == 200

@pytest.mark.asyncio
async def test_update_case_evidence_checklist(client: AsyncClient):
    # Register and get token
    register_res = await client.post(
        "/api/auth/register",
        json={"email": "evidence_update@example.com", "password": "password123", "name": "Evidence Update User"},
    )
    token = register_res.json()["session"]["access_token"]
    
    # Create case
    create_res = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation": [], "evidence": [], "status": "draft"},
    )
    case_id = create_res.json()["id"]
    
    # Update case with evidence_checklist
    evidence_checklist = [
        {"item": "Chat Logs", "status": "available"}
    ]
    
    # Existing API uses POST to /api/cases with ID to update
    response = await client.post(
        "/api/cases",
        headers={"Authorization": f"Bearer {token}"},
        json={"id": case_id, "evidence_checklist": evidence_checklist, "status": "draft"},
    )
    
    # This assertion is expected to fail initially
    assert response.status_code == 200
    
    # Verify update
    get_res = await client.get(
        f"/api/cases/{case_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    saved_case = get_res.json()
    assert saved_case.get("evidence_checklist") == evidence_checklist