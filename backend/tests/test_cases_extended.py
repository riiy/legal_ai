from unittest.mock import patch

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.auth_helper import register_and_login


@pytest_asyncio.fixture
async def setup_case(client: AsyncClient, session: AsyncSession):
    token = await register_and_login(client, session, "user_ext@example.com", "password123", "User Ext")
    case_data = {
        "conversation": [{"role": "user", "content": "Hello"}],
        "evidence": [],
        "evidence_checklist": [],
        "status": "draft",
    }
    response = await client.post("/api/cases", headers={"Authorization": f"Bearer {token}"}, json=case_data)
    case_id = response.json()["id"]
    return token, case_id


@pytest.mark.asyncio
async def test_update_case(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    update_data = {
        "id": case_id,
        "conversation": [{"role": "user", "content": "Updated content"}],
        "evidence": [{"name": "evidence1"}],
        "evidence_checklist": [{"item": "check1", "status": "done"}],
        "status": "analyzed",
    }
    response = await client.post("/api/cases", headers={"Authorization": f"Bearer {token}"}, json=update_data)
    assert response.status_code == 200
    assert response.json()["success"] is True

    get_res = await client.get(f"/api/cases/{case_id}", headers={"Authorization": f"Bearer {token}"})
    assert get_res.json()["status"] == "analyzed"
    assert len(get_res.json()["conversation"]) == 1
    assert get_res.json()["conversation"][0]["content"] == "Updated content"

    # Test status progression regression prevention
    downgrade_data = {
        "id": case_id,
        "conversation": [{"role": "user", "content": "Updated content 2"}],
        "evidence": [],
        "evidence_checklist": [],
        "status": "draft",  # Should be ignored because currently analyzed
    }
    await client.post("/api/cases", headers={"Authorization": f"Bearer {token}"}, json=downgrade_data)
    downgraded_get_res = await client.get(f"/api/cases/{case_id}", headers={"Authorization": f"Bearer {token}"})
    assert downgraded_get_res.json()["status"] == "analyzed"  # Remained analyzed


@pytest.mark.asyncio
async def test_get_case_not_found(client: AsyncClient, session: AsyncSession, setup_case):
    token, _ = setup_case
    response = await client.get("/api/cases/invalid_id", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_case_not_found(client: AsyncClient, session: AsyncSession, setup_case):
    token, _ = setup_case
    response = await client.delete("/api/cases/invalid_id", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_chat_with_case_success(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case

    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.chat_with_tokens", return_value=("AI Reply", ["sup1"], 1500, "greeting")),
        patch("app.api.cases.point_service.consume_case_tokens", return_value=True),
        patch("app.api.cases.point_service.get_user_balance", return_value=850),
    ):
        response = await client.post(
            f"/api/cases/{case_id}/chat", headers={"Authorization": f"Bearer {token}"}, json={"message": "New chat"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["response"] == "AI Reply"
        assert data["tokens_used"] == 1500
        assert data["points_balance"] == 850
        assert data["suggested_replies"] == ["sup1"]
        assert data["reply_type"] == "greeting"


@pytest.mark.asyncio
async def test_chat_with_case_insufficient_points(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with patch("app.api.cases.point_service.can_user_create_case", return_value=False):
        response = await client.post(
            f"/api/cases/{case_id}/chat", headers={"Authorization": f"Bearer {token}"}, json={"message": "New chat"}
        )
        assert response.status_code == 402
        assert "积分不足" in response.json()["detail"]


@pytest.mark.asyncio
async def test_chat_with_case_not_found(client: AsyncClient, session: AsyncSession, setup_case):
    token, _ = setup_case
    response = await client.post(
        "/api/cases/invalid_id/chat", headers={"Authorization": f"Bearer {token}"}, json={"message": "New chat"}
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_chat_with_case_consume_exception(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.chat_with_tokens", return_value=("AI Reply", [], 1500, "greeting")),
        patch("app.api.cases.point_service.consume_case_tokens", side_effect=ValueError("Insufficient balance")),
        patch("app.api.cases.point_service.get_user_balance", side_effect=Exception("DB Error")),
    ):
        response = await client.post(
            f"/api/cases/{case_id}/chat", headers={"Authorization": f"Bearer {token}"}, json={"message": "New chat"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["response"] == "AI Reply"
        assert data["points_balance"] == 0  # fallback amount


@pytest.mark.asyncio
async def test_chat_with_case_consume_general_exception(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.chat_with_tokens", return_value=("AI Reply", [], 1500, "greeting")),
        patch("app.api.cases.point_service.consume_case_tokens", side_effect=Exception("General Error")),
        patch("app.api.cases.point_service.get_user_balance", return_value=850),
    ):
        response = await client.post(
            f"/api/cases/{case_id}/chat", headers={"Authorization": f"Bearer {token}"}, json={"message": "New chat"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["response"] == "AI Reply"
        assert data["points_balance"] == 850


@pytest.mark.asyncio
async def test_analyze_evidence_needs_success(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.analyze_evidence_needs", return_value=(["Need contract"], 500)),
        patch("app.api.cases.point_service.consume_case_tokens", return_value=True),
    ):
        response = await client.post(
            f"/api/cases/{case_id}/evidence/analyze", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        assert response.json()["suggestions"] == ["Need contract"]


@pytest.mark.asyncio
async def test_analyze_evidence_needs_insufficient_points(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with patch("app.api.cases.point_service.can_user_create_case", return_value=False):
        response = await client.post(
            f"/api/cases/{case_id}/evidence/analyze", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 402


@pytest.mark.asyncio
async def test_analyze_evidence_needs_not_found(client: AsyncClient, session: AsyncSession, setup_case):
    token, _ = setup_case
    response = await client.post("/api/cases/invalid_id/evidence/analyze", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_analyze_evidence_consume_exception(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.analyze_evidence_needs", return_value=(["Need contract"], 500)),
        patch("app.api.cases.point_service.consume_case_tokens", side_effect=Exception("Failed to log points")),
    ):
        response = await client.post(
            f"/api/cases/{case_id}/evidence/analyze", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        assert response.json()["suggestions"] == ["Need contract"]


@pytest.mark.asyncio
async def test_generate_case_report_success(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    report_data = {
        "summary": "Case Summary",
        "analysis": "Analysis",
        "win_rate": "70%",
        "verdict_prediction": "Win",
        "next_steps": ["Step 1"],
        "legal_field": "Civil",
    }
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.generate_report", return_value=(report_data, 2000)),
        patch("app.api.cases.point_service.consume_case_tokens", return_value=True),
    ):
        response = await client.post(f"/api/cases/{case_id}/report", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["summary"] == "Case Summary"


@pytest.mark.asyncio
async def test_generate_case_report_insufficient_points(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with patch("app.api.cases.point_service.can_user_create_case", return_value=False):
        response = await client.post(f"/api/cases/{case_id}/report", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 402


@pytest.mark.asyncio
async def test_generate_case_report_not_found(client: AsyncClient, session: AsyncSession, setup_case):
    token, _ = setup_case
    response = await client.post("/api/cases/invalid_id/report", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_generate_case_report_consume_exception(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    report_data = {"summary": "Valid"}
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.generate_report", return_value=(report_data, 100)),
        patch("app.api.cases.point_service.consume_case_tokens", side_effect=Exception("Failed")),
    ):
        response = await client.post(f"/api/cases/{case_id}/report", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["summary"] == "Valid"


@pytest.mark.asyncio
async def test_generate_case_verdict_success(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case

    # First set an analysis so verdict can use it
    update_data = {
        "id": case_id,
        "conversation": [{"role": "user", "content": "Updated content"}],
        "evidence": [],
        "evidence_checklist": [],
        "status": "analyzed",
    }
    await client.post("/api/cases", headers={"Authorization": f"Bearer {token}"}, json=update_data)

    # Needs to be mocked into existing case analysis.
    # To properly simulate the test, let's inject case analysis via the report endpoint since it sets case.analysis
    report_data = {"summary": "Sum", "legal_field": "Civ"}
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.generate_report", return_value=(report_data, 0)),
        patch("app.api.cases.point_service.consume_case_tokens", return_value=True),
    ):
        await client.post(f"/api/cases/{case_id}/report", headers={"Authorization": f"Bearer {token}"})

    # Now generate verdict
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.generate_verdict", return_value=("You win", 1500)),
        patch("app.api.cases.point_service.consume_case_tokens", return_value=True),
    ):
        response = await client.post(f"/api/cases/{case_id}/verdict", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["verdict"] == "You win"

        # Verify it updated analysis dictionary
        get_res = await client.get(f"/api/cases/{case_id}", headers={"Authorization": f"Bearer {token}"})
        assert get_res.json()["analysis"]["detailed_verdict"] == "You win"


@pytest.mark.asyncio
async def test_generate_case_verdict_insufficient_points(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with patch("app.api.cases.point_service.can_user_create_case", return_value=False):
        response = await client.post(f"/api/cases/{case_id}/verdict", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 402


@pytest.mark.asyncio
async def test_generate_case_verdict_not_found(client: AsyncClient, session: AsyncSession, setup_case):
    token, _ = setup_case
    response = await client.post("/api/cases/invalid_id/verdict", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_generate_case_verdict_consume_exception(client: AsyncClient, session: AsyncSession, setup_case):
    token, case_id = setup_case
    with (
        patch("app.api.cases.point_service.can_user_create_case", return_value=True),
        patch("app.api.cases.ai_service.generate_verdict", return_value=("You lose", 1500)),
        patch("app.api.cases.point_service.consume_case_tokens", side_effect=Exception("Error")),
    ):
        response = await client.post(f"/api/cases/{case_id}/verdict", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["verdict"] == "You lose"
