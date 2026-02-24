from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from httpx import AsyncClient

from app.auth_utils import get_password_hash
from app.models import Case, Lawyer, User


@pytest_asyncio.fixture
async def msg_setup_data(session):
    u1 = User(
        email="msguser@test.com", name="Msg User", hashed_password=get_password_hash("pw"), is_email_verified=True
    )
    l1 = Lawyer(
        email="msglawyer@test.com",
        name="Msg Lawyer",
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

    # Add a case for the user
    c1 = Case(user_id=u1.id, status="analyzed", is_deleted=False)
    session.add(c1)
    await session.commit()
    await session.refresh(c1)

    from app.models import LawyerCaseAccess

    access = LawyerCaseAccess(lawyer_id=l1.id, case_id=c1.id, contact_unlocked=True)
    session.add(access)
    await session.commit()

    return u1, l1, c1


@pytest_asyncio.fixture
async def user_token(client, msg_setup_data):
    login_res = await client.post("/api/auth/login", json={"email": "msguser@test.com", "password": "pw"})
    return login_res.json()["session"]["access_token"]


@pytest_asyncio.fixture
async def lawyer_token(client, msg_setup_data):
    login_res = await client.post("/api/lawyer/auth/login", json={"email": "msglawyer@test.com", "password": "pw"})
    return login_res.json()["session"]["access_token"]


# --- User Endpoints ---


@pytest.mark.asyncio
async def test_user_get_conversations(client: AsyncClient, user_token):
    with patch("app.api.messages.messaging_service.get_conversations", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = [
            {
                "id": "conv1",
                "case_id": "c1",
                "user_id": "u1",
                "lawyer_id": "l1",
                "unread_count": 2,
                "created_at": datetime.now(UTC),
            }
        ]
        response = await client.get(
            "/api/messages/user/conversations", headers={"Authorization": f"Bearer {user_token}"}
        )
        assert response.status_code == 200
        assert response.json()["total_unread"] == 2


@pytest.mark.asyncio
async def test_user_get_messages(client: AsyncClient, user_token):
    with patch("app.api.messages.messaging_service.get_messages", new_callable=AsyncMock) as mock_msgs:
        mock_msgs.return_value = (
            [
                {
                    "id": "m1",
                    "conversation_id": "conv1",
                    "sender_type": "user",
                    "sender_id": "u1",
                    "created_at": datetime.now(UTC),
                }
            ],
            False,
        )
        response = await client.get(
            "/api/messages/user/conversations/conv1/messages", headers={"Authorization": f"Bearer {user_token}"}
        )
        assert response.status_code == 200
        assert len(response.json()["messages"]) == 1


@pytest.mark.asyncio
async def test_user_send_message(client: AsyncClient, user_token):
    with patch("app.api.messages.messaging_service.send_message", new_callable=AsyncMock) as mock_send:
        mock_send.return_value = {
            "id": "m1",
            "conversation_id": "conv1",
            "sender_type": "user",
            "sender_id": "u1",
            "created_at": datetime.now(UTC),
        }
        response = await client.post(
            "/api/messages/user/conversations/conv1/messages",
            headers={"Authorization": f"Bearer {user_token}"},
            json={"content": "hello", "message_type": "text"},
        )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_user_mark_read(client: AsyncClient, user_token):
    with patch("app.api.messages.messaging_service.mark_as_read", new_callable=AsyncMock) as mock_read:
        mock_read.return_value = 5
        response = await client.put(
            "/api/messages/user/conversations/conv1/read", headers={"Authorization": f"Bearer {user_token}"}
        )
        assert response.status_code == 200
        assert response.json()["marked_count"] == 5


@pytest.mark.asyncio
async def test_user_unread_count(client: AsyncClient, user_token):
    with patch("app.api.messages.messaging_service.get_total_unread_count", new_callable=AsyncMock) as mock_count:
        mock_count.return_value = 10
        response = await client.get(
            "/api/messages/user/unread-count", headers={"Authorization": f"Bearer {user_token}"}
        )
        assert response.status_code == 200
        assert response.json()["total_unread"] == 10


@pytest.mark.asyncio
async def test_user_search_messages(client: AsyncClient, user_token):
    with patch("app.api.messages.messaging_service.search_messages", new_callable=AsyncMock) as mock_search:
        mock_search.return_value = [
            {
                "id": "m2",
                "conversation_id": "conv1",
                "sender_type": "user",
                "sender_id": "u1",
                "created_at": datetime.now(UTC),
            }
        ]
        response = await client.get(
            "/api/messages/user/search?q=test", headers={"Authorization": f"Bearer {user_token}"}
        )
        assert response.status_code == 200
        assert len(response.json()["messages"]) == 1

        # empty query
        response2 = await client.get("/api/messages/user/search?q=", headers={"Authorization": f"Bearer {user_token}"})
        assert response2.status_code == 400


# --- Lawyer Endpoints ---


@pytest.mark.asyncio
async def test_lawyer_create_conversation(client: AsyncClient, lawyer_token, msg_setup_data, session):
    u1, l1, c1 = msg_setup_data

    # Update case to belong to the lawyer so messaging service allows creation
    c1.lawyer_id = l1.id
    session.add(c1)
    await session.commit()

    response = await client.post(
        "/api/messages/lawyer/conversations",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json={"case_id": c1.id},
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_create_conv_case_not_found(client: AsyncClient, lawyer_token):
    response = await client.post(
        "/api/messages/lawyer/conversations",
        headers={"Authorization": f"Bearer {lawyer_token}"},
        json={"case_id": "invalid_case"},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_lawyer_get_conversations(client: AsyncClient, lawyer_token):
    with patch("app.api.messages.messaging_service.get_conversations", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = [
            {
                "id": "conv2",
                "case_id": "c1",
                "user_id": "u1",
                "lawyer_id": "l1",
                "unread_count": 0,
                "created_at": datetime.now(UTC),
            }
        ]
        response = await client.get(
            "/api/messages/lawyer/conversations", headers={"Authorization": f"Bearer {lawyer_token}"}
        )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_get_messages(client: AsyncClient, lawyer_token):
    with patch("app.api.messages.messaging_service.get_messages", new_callable=AsyncMock) as mock_msgs:
        mock_msgs.return_value = ([], False)
        response = await client.get(
            "/api/messages/lawyer/conversations/conv2/messages", headers={"Authorization": f"Bearer {lawyer_token}"}
        )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_send_message(client: AsyncClient, lawyer_token):
    with patch("app.api.messages.messaging_service.send_message", new_callable=AsyncMock) as mock_send:
        mock_send.return_value = {
            "id": "m11",
            "conversation_id": "conv2",
            "sender_type": "lawyer",
            "sender_id": "l1",
            "created_at": datetime.now(UTC),
        }
        response = await client.post(
            "/api/messages/lawyer/conversations/conv2/messages",
            headers={"Authorization": f"Bearer {lawyer_token}"},
            json={"content": "hello user", "message_type": "text"},
        )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_mark_read(client: AsyncClient, lawyer_token):
    with patch("app.api.messages.messaging_service.mark_as_read", new_callable=AsyncMock) as mock_read:
        mock_read.return_value = 1
        response = await client.put(
            "/api/messages/lawyer/conversations/conv2/read", headers={"Authorization": f"Bearer {lawyer_token}"}
        )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_unread_count(client: AsyncClient, lawyer_token):
    with patch("app.api.messages.messaging_service.get_total_unread_count", new_callable=AsyncMock) as mock_count:
        mock_count.return_value = 0
        response = await client.get(
            "/api/messages/lawyer/unread-count", headers={"Authorization": f"Bearer {lawyer_token}"}
        )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_lawyer_search_messages(client: AsyncClient, lawyer_token):
    with patch("app.api.messages.messaging_service.search_messages", new_callable=AsyncMock) as mock_search:
        mock_search.return_value = [
            {
                "id": "m11",
                "conversation_id": "conv2",
                "sender_type": "lawyer",
                "sender_id": "l1",
                "created_at": datetime.now(UTC),
            }
        ]
        response = await client.get(
            "/api/messages/lawyer/search?q=testlawyer", headers={"Authorization": f"Bearer {lawyer_token}"}
        )
        assert response.status_code == 200

        response2 = await client.get(
            "/api/messages/lawyer/search?q=", headers={"Authorization": f"Bearer {lawyer_token}"}
        )
        assert response2.status_code == 400


# Error Edge Cases
@pytest.mark.asyncio
async def test_user_send_message_permission_error(client: AsyncClient, user_token):
    with patch("app.api.messages.messaging_service.send_message", new_callable=AsyncMock) as mock_send:
        mock_send.side_effect = PermissionError("Not allowed")
        response = await client.post(
            "/api/messages/user/conversations/conv1/messages",
            headers={"Authorization": f"Bearer {user_token}"},
            json={"content": "hello", "message_type": "text"},
        )
        assert response.status_code == 403


@pytest.mark.asyncio
async def test_lawyer_send_message_value_error(client: AsyncClient, lawyer_token):
    with patch("app.api.messages.messaging_service.send_message", new_callable=AsyncMock) as mock_send:
        mock_send.side_effect = ValueError("Invalid data")
        response = await client.post(
            "/api/messages/lawyer/conversations/conv1/messages",
            headers={"Authorization": f"Bearer {lawyer_token}"},
            json={"content": "hello", "message_type": "text"},
        )
        assert response.status_code == 400
