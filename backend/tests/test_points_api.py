from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio

from app.auth_utils import get_password_hash
from app.models import Lawyer, User


@pytest_asyncio.fixture
async def pts_setup_data(session):
    u1 = User(
        email="ptsuser@test.com", name="Pts User", hashed_password=get_password_hash("pw"), is_email_verified=True
    )
    l1 = Lawyer(
        email="ptslawyer@test.com",
        name="Pts Lawyer",
        hashed_password=get_password_hash("pw"),
        verified=True,
        is_email_verified=True,
        law_firm="Test Firm",
        license_number="12345",
        specialties=["Civil"],
        phone="12345678",
    )
    session.add_all([u1, l1])
    await session.commit()
    await session.refresh(u1)
    await session.refresh(l1)
    return u1, l1


@pytest_asyncio.fixture
async def user_token(client, pts_setup_data):
    login_res = await client.post("/api/auth/login", json={"email": "ptsuser@test.com", "password": "pw"})
    return login_res.json()["session"]["access_token"]


@pytest_asyncio.fixture
async def lawyer_token(client, pts_setup_data):
    login_res = await client.post("/api/lawyer/auth/login", json={"email": "ptslawyer@test.com", "password": "pw"})
    return login_res.json()["session"]["access_token"]


# --- User Points ---


@pytest.mark.asyncio
async def test_user_balance(client, user_token):
    with patch("app.api.points.point_service.get_user_account", new_callable=AsyncMock) as mock_acc:
        mock_acc.return_value = {"user_id": "u1", "balance": 100, "total_earned": 100, "total_spent": 0}
        response = await client.get("/api/points/user/balance", headers={"Authorization": f"Bearer {user_token}"})
        assert response.status_code == 200
        assert response.json()["balance"] == 100


@pytest.mark.asyncio
async def test_user_balance_not_found(client, user_token):
    with patch("app.api.points.point_service.get_user_account", new_callable=AsyncMock) as mock_acc:
        mock_acc.return_value = None
        response = await client.get("/api/points/user/balance", headers={"Authorization": f"Bearer {user_token}"})
        assert response.status_code == 404


@pytest.mark.asyncio
async def test_user_transactions(client, user_token):
    with patch("app.api.points.point_service.get_transactions", new_callable=AsyncMock) as mock_tx:
        mock_tx.return_value = (
            [
                {
                    "id": "t1",
                    "amount": 10,
                    "balance_after": 110,
                    "transaction_type": "daily_checkin",
                    "reference_id": None,
                    "description": "checkin",
                    "created_at": datetime.now(),
                }
            ],
            1,
        )
        response = await client.get("/api/points/user/transactions", headers={"Authorization": f"Bearer {user_token}"})
        assert response.status_code == 200
        assert response.json()["total"] == 1


@pytest.mark.asyncio
async def test_user_checkin(client, user_token):
    with patch("app.api.points.point_service.daily_checkin", new_callable=AsyncMock) as mock_chk:
        mock_chk.return_value = {"success": True, "points_awarded": 10, "message": "OK", "today_checked": True}
        response = await client.post("/api/points/user/checkin", headers={"Authorization": f"Bearer {user_token}"})
        assert response.status_code == 200
        assert response.json()["points_awarded"] == 10


@pytest.mark.asyncio
async def test_user_checkin_fail(client, user_token):
    with patch("app.api.points.point_service.daily_checkin", new_callable=AsyncMock) as mock_chk:
        mock_chk.side_effect = Exception("Already checked in")
        response = await client.post("/api/points/user/checkin", headers={"Authorization": f"Bearer {user_token}"})
        assert response.status_code == 400


@pytest.mark.asyncio
async def test_user_invite(client, user_token):
    with patch("app.api.points.point_service.generate_invitation_code", new_callable=AsyncMock) as mock_inv:

        class MockCode:
            code = "XYZ123"
            invitee_type = "user"
            status = "active"
            points_awarded = 0
            created_at = datetime.now()

        mock_inv.return_value = MockCode()
        response = await client.post(
            "/api/points/user/invite", json={"invitee_type": "user"}, headers={"Authorization": f"Bearer {user_token}"}
        )
        assert response.status_code == 200
        assert response.json()["code"] == "XYZ123"


@pytest.mark.asyncio
async def test_user_invite_invalid_type(client, user_token):
    response = await client.post(
        "/api/points/user/invite", json={"invitee_type": "invalid"}, headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_user_invitations(client, user_token):
    with patch("app.api.points.point_service.get_user_invitation_codes", new_callable=AsyncMock) as mock_codes:

        class MockCode:
            code = "XYZ123"
            invitee_type = "user"
            status = "active"
            points_awarded = 0
            created_at = datetime.now()

        mock_codes.return_value = [MockCode()]
        response = await client.get("/api/points/user/invitations", headers={"Authorization": f"Bearer {user_token}"})
        assert response.status_code == 200


# --- Lawyer Points ---


@pytest.mark.asyncio
async def test_lawyer_balance(client, lawyer_token):
    with patch("app.api.points.point_service.get_lawyer_account", new_callable=AsyncMock) as mock_acc:
        mock_acc.return_value = {
            "lawyer_id": "l1",
            "balance": 500,
            "total_earned": 500,
            "total_spent": 0,
            "total_recharged": 0,
        }
        response = await client.get("/api/points/lawyer/balance", headers={"Authorization": f"Bearer {lawyer_token}"})
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_checkin(client, lawyer_token):
    with patch("app.api.points.point_service.daily_checkin", new_callable=AsyncMock) as mock_chk:
        mock_chk.return_value = {"success": True, "points_awarded": 20, "message": "OK", "today_checked": True}
        response = await client.post("/api/points/lawyer/checkin", headers={"Authorization": f"Bearer {lawyer_token}"})
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_invite(client, lawyer_token):
    with patch("app.api.points.point_service.generate_invitation_code", new_callable=AsyncMock) as mock_inv:

        class MockCode:
            code = "LCODE"
            invitee_type = "user"
            status = "active"
            points_awarded = 0
            created_at = datetime.now()

        mock_inv.return_value = MockCode()
        response = await client.post(
            "/api/points/lawyer/invite",
            json={"invitee_type": "user"},
            headers={"Authorization": f"Bearer {lawyer_token}"},
        )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_recharge(client, lawyer_token):
    with patch("app.api.points.point_service.recharge_lawyer", new_callable=AsyncMock) as mock_recharge:
        mock_recharge.return_value = {
            "success": True,
            "order_id": "o1",
            "points_added": 1000,
            "new_balance": 1000,
            "message": "Recharged",
        }
        response = await client.post(
            "/api/points/lawyer/recharge",
            json={"amount": 1000},
            headers={"Authorization": f"Bearer {lawyer_token}", "X-Operation-ID": "test-id"},
        )
        assert response.status_code == 200


# --- Public Endpoints ---
@pytest.mark.asyncio
async def test_check_invitation_code(client):
    with patch("app.api.points.point_service.get_invitation_code", new_callable=AsyncMock) as mock_code:

        class MockCode:
            invitee_type = "user"
            points_awarded = 50

        mock_code.return_value = MockCode()
        response = await client.get("/api/points/invitation/VALIDCODE")
        assert response.status_code == 200
        assert response.json()["valid"] is True


@pytest.mark.asyncio
async def test_check_invitation_code_not_found(client):
    with patch("app.api.points.point_service.get_invitation_code", new_callable=AsyncMock) as mock_code:
        mock_code.return_value = None
        response = await client.get("/api/points/invitation/INVALIDCODE")
        assert response.status_code == 404
