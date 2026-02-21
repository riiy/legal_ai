"""
Tests for the messaging feature.

Tests conversation creation, message sending, read receipts,
unread counts, authorization, and search.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Case, Lawyer, LawyerCaseAccess, User
from app.services.messaging_service import MessagingService


@pytest.fixture
def messaging_service():
    return MessagingService()


async def _create_user_and_lawyer(session: AsyncSession) -> tuple[str, str]:
    """Create a user and a lawyer, return (user_id, lawyer_id)."""
    user = User(email="user@test.com", name="Test User", hashed_password="hashed_pw")
    lawyer = Lawyer(
        email="lawyer@test.com",
        name="Test Lawyer",
        hashed_password="hashed_pw",
        law_firm="Test Firm",
        license_number="LIC123",
        phone="13800000000",
        specialties=["民事"],
    )
    session.add(user)
    session.add(lawyer)
    await session.commit()
    await session.refresh(user)
    await session.refresh(lawyer)
    return user.id, lawyer.id


async def _create_two_users_and_lawyer(session: AsyncSession) -> tuple[str, str, str]:
    """Create two users and one lawyer, return (user1_id, user2_id, lawyer_id)."""
    user1 = User(email="u1@test.com", name="User1", hashed_password="hashed_pw")
    user2 = User(email="u2@test.com", name="User2", hashed_password="hashed_pw")
    lawyer = Lawyer(
        email="lawyer@test.com",
        name="Test Lawyer",
        hashed_password="hashed_pw",
        law_firm="Test Firm",
        license_number="LIC123",
        phone="13800000000",
        specialties=["民事"],
    )
    session.add_all([user1, user2, lawyer])
    await session.commit()
    await session.refresh(user1)
    await session.refresh(user2)
    await session.refresh(lawyer)
    return user1.id, user2.id, lawyer.id


async def _create_case(session: AsyncSession, user_id: str) -> str:
    """Create a case and return case_id."""
    case = Case(user_id=user_id, conversation=[], status="analyzed")
    session.add(case)
    await session.commit()
    await session.refresh(case)
    return case.id


async def _unlock_case_contact(session: AsyncSession, lawyer_id: str, case_id: str) -> None:
    """Create a LawyerCaseAccess record with contact unlocked."""
    access = LawyerCaseAccess(
        lawyer_id=lawyer_id,
        case_id=case_id,
        detail_unlocked=True,
        contact_unlocked=True,
        detail_points_paid=0,
        contact_points_paid=0,
    )
    session.add(access)
    await session.commit()


# ---- Conversation Tests ----


@pytest.mark.asyncio
async def test_create_conversation_success(session: AsyncSession, messaging_service: MessagingService):
    """Lawyer can create conversation for an unlocked case."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)

    assert conv.id is not None
    assert conv.case_id == case_id
    assert conv.user_id == user_id
    assert conv.lawyer_id == lawyer_id
    assert conv.status == "active"


@pytest.mark.asyncio
async def test_create_conversation_denied_without_unlock(session: AsyncSession, messaging_service: MessagingService):
    """Lawyer cannot create conversation without unlocking contact."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)

    with pytest.raises(PermissionError, match="尚未解锁"):
        await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)


@pytest.mark.asyncio
async def test_create_conversation_idempotent(session: AsyncSession, messaging_service: MessagingService):
    """Creating a conversation twice returns the same conversation."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv1 = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)
    conv2 = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)

    assert conv1.id == conv2.id


# ---- Message Tests ----


@pytest.mark.asyncio
async def test_send_and_get_messages(session: AsyncSession, messaging_service: MessagingService):
    """Both user and lawyer can send and retrieve messages."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)
    conv_id = conv.id

    # Lawyer sends first message
    msg1 = await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="你好，我是王律师")
    assert msg1["content"] == "你好，我是王律师"
    assert msg1["sender_type"] == "lawyer"
    assert msg1["sender_name"] == "Test Lawyer"

    # User replies
    msg2 = await messaging_service.send_message(session, conv_id, "user", user_id, content="请问怎么收费？")
    assert msg2["content"] == "请问怎么收费？"
    assert msg2["sender_type"] == "user"

    # Get messages
    messages, has_more = await messaging_service.get_messages(session, conv_id, "user", user_id)
    assert len(messages) == 2
    assert messages[0]["content"] == "你好，我是王律师"
    assert messages[1]["content"] == "请问怎么收费？"
    assert has_more is False


@pytest.mark.asyncio
async def test_send_message_unauthorized(session: AsyncSession, messaging_service: MessagingService):
    """User cannot send messages in a conversation they don't belong to."""
    user1_id, user2_id, lawyer_id = await _create_two_users_and_lawyer(session)
    case_id = await _create_case(session, user1_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv = await messaging_service.create_conversation(session, case_id, user1_id, lawyer_id)
    conv_id = conv.id

    # User2 should not be able to send messages
    with pytest.raises(PermissionError, match="没有权限"):
        await messaging_service.send_message(session, conv_id, "user", user2_id, content="侵入")


# ---- Read Receipt Tests ----


@pytest.mark.asyncio
async def test_mark_as_read(session: AsyncSession, messaging_service: MessagingService):
    """Marking messages as read updates status and read_at."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)
    conv_id = conv.id

    # Lawyer sends 2 messages
    await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="消息1")
    await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="消息2")

    # User reads
    count = await messaging_service.mark_as_read(session, conv_id, "user", user_id)
    assert count == 2

    # Verify messages are marked as read
    messages, _ = await messaging_service.get_messages(session, conv_id, "user", user_id)
    for msg in messages:
        if msg["sender_type"] == "lawyer":
            assert msg["status"] == "read"
            assert msg["read_at"] is not None


# ---- Unread Count Tests ----


@pytest.mark.asyncio
async def test_unread_count(session: AsyncSession, messaging_service: MessagingService):
    """Unread count reflects messages from the other party."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)
    conv_id = conv.id

    # No messages yet
    assert await messaging_service.get_total_unread_count(session, "user", user_id) == 0

    # Lawyer sends 3 messages
    await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="A")
    await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="B")
    await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="C")

    # User has 3 unread
    assert await messaging_service.get_total_unread_count(session, "user", user_id) == 3

    # Lawyer has 0 unread (own messages don't count)
    assert await messaging_service.get_total_unread_count(session, "lawyer", lawyer_id) == 0

    # User reads all
    await messaging_service.mark_as_read(session, conv_id, "user", user_id)
    assert await messaging_service.get_total_unread_count(session, "user", user_id) == 0


# ---- Search Tests ----


@pytest.mark.asyncio
async def test_search_messages(session: AsyncSession, messaging_service: MessagingService):
    """Search finds messages containing the query string."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)
    conv_id = conv.id

    await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="房屋租赁合同纠纷")
    await messaging_service.send_message(session, conv_id, "user", user_id, content="请问费用多少")
    await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="收费标准如下")

    # Search for "费"
    results = await messaging_service.search_messages(session, "user", user_id, "费")
    assert len(results) == 2  # "请问费用多少" and "收费标准如下"

    # Search for "合同"
    results = await messaging_service.search_messages(session, "user", user_id, "合同")
    assert len(results) == 1


# ---- Conversation List Tests ----


@pytest.mark.asyncio
async def test_get_conversations_with_details(session: AsyncSession, messaging_service: MessagingService):
    """Conversation list includes participant names, unread count, and last message."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)
    conv_id = conv.id
    await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="你好")

    # Get user's conversations
    convs = await messaging_service.get_conversations(session, "user", user_id)
    assert len(convs) == 1
    assert convs[0]["user_name"] == "Test User"
    assert convs[0]["lawyer_name"] == "Test Lawyer"
    assert convs[0]["unread_count"] == 1
    assert convs[0]["last_message"]["content"] == "你好"

    # Get lawyer's conversations
    convs = await messaging_service.get_conversations(session, "lawyer", lawyer_id)
    assert len(convs) == 1
    assert convs[0]["unread_count"] == 0  # Lawyer's own message doesn't count


# ---- Polling Tests ----


@pytest.mark.asyncio
async def test_get_messages_since(session: AsyncSession, messaging_service: MessagingService):
    """Polling with ?since= returns only new messages."""
    user_id, lawyer_id = await _create_user_and_lawyer(session)
    case_id = await _create_case(session, user_id)
    await _unlock_case_contact(session, lawyer_id, case_id)

    conv = await messaging_service.create_conversation(session, case_id, user_id, lawyer_id)
    conv_id = conv.id

    msg1 = await messaging_service.send_message(session, conv_id, "lawyer", lawyer_id, content="First")
    _ = await messaging_service.send_message(session, conv_id, "user", user_id, content="Second")

    # Poll since msg1 — should get only msg2
    messages, _ = await messaging_service.get_messages(session, conv_id, "user", user_id, since=msg1["id"])
    assert len(messages) == 1
    assert messages[0]["content"] == "Second"
