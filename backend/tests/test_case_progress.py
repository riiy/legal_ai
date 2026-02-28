"""
Integration tests for case progress tracking service.

Tests cover:
- CaseLawyerRelation creation and status transitions
- CaseMilestone management
- CaseNotification creation and read status
"""

from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Case, Lawyer, User
from app.models.case_progress import CaseNotification
from app.schemas.case_progress import NotificationEventTypes
from app.services.case_progress_service import CaseProgressService


@pytest_asyncio.fixture
async def test_user(session: AsyncSession):
    """Create a test user."""
    user = User(
        email="test_user_progress@example.com",
        name="测试用户",
        hashed_password="$argon2id$v=19$m=65536,t=3,p=4$example",
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    # Ensure id is accessible
    _ = user.id
    return user


@pytest_asyncio.fixture
async def test_lawyer(session: AsyncSession):
    """Create a test lawyer."""
    lawyer = Lawyer(
        email="test_lawyer_progress@example.com",
        name="张律师",
        hashed_password="$argon2id$v=19$m=65536,t=3,p=4$example",
        law_firm="测试律师事务所",
        license_number="123456789",
        specialties=["民事诉讼", "合同纠纷"],
        phone="13800138000",
    )
    session.add(lawyer)
    await session.commit()
    await session.refresh(lawyer)
    return lawyer


@pytest_asyncio.fixture
async def test_case(session: AsyncSession, test_user: User):
    """Create a test case."""
    case = Case(
        user_id=test_user.id,
        conversation=[{"role": "user", "content": "测试案件"}],
        status="analyzed",
    )
    session.add(case)
    await session.commit()
    await session.refresh(case)
    return case


@pytest.mark.asyncio
async def test_create_relation(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test creating a case-lawyer relation."""
    relation = await CaseProgressService.create_relation(
        db=session,
        case_id=test_case.id,
        lawyer_id=test_lawyer.id,
        user_id=test_user.id,
        request_message="请帮助我的案件",
    )

    assert relation.case_id == test_case.id
    assert relation.lawyer_id == test_lawyer.id
    assert relation.user_id == test_user.id
    assert relation.status == "pending"
    assert relation.request_message == "请帮助我的案件"

    # Verify notification was created
    notifications = await CaseProgressService.get_notifications_for_user(session, test_lawyer.id, "lawyer")
    assert len(notifications) > 0
    assert notifications[0].event_type == NotificationEventTypes.LAWYER_RESPONSE


@pytest.mark.asyncio
async def test_respond_to_relation_accept(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test lawyer accepting a contact request."""
    # Create relation
    relation = await CaseProgressService.create_relation(
        db=session,
        case_id=test_case.id,
        lawyer_id=test_lawyer.id,
        user_id=test_user.id,
    )

    # Respond with accept
    updated = await CaseProgressService.respond_to_relation(
        db=session,
        relation_id=relation.id,
        status="accepted",
    )

    assert updated.status == "accepted"
    assert updated.accepted_at is not None
    assert updated.responded_at is not None

    # Verify milestone was created
    milestones = await CaseProgressService.get_milestones_for_case(session, test_case.id)
    assert len(milestones) > 0
    assert milestones[0].milestone_type == "status_change"

    # Verify user received notification
    notifications = await CaseProgressService.get_notifications_for_user(session, test_user.id, "user")
    assert len(notifications) > 0
    assert notifications[0].event_type == NotificationEventTypes.CASE_ACCEPTED


@pytest.mark.asyncio
async def test_respond_to_relation_reject(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test lawyer rejecting a contact request."""
    # Create relation
    relation = await CaseProgressService.create_relation(
        db=session,
        case_id=test_case.id,
        lawyer_id=test_lawyer.id,
        user_id=test_user.id,
    )

    # Respond with reject
    updated = await CaseProgressService.respond_to_relation(
        db=session,
        relation_id=relation.id,
        status="rejected",
        rejection_reason="目前案件已满",
    )

    assert updated.status == "rejected"
    assert updated.rejection_reason == "目前案件已满"

    # Verify user received rejection notification
    notifications = await CaseProgressService.get_notifications_for_user(session, test_user.id, "user")
    assert len(notifications) > 0
    assert notifications[0].event_type == NotificationEventTypes.CASE_REJECTED
    assert "拒绝" in notifications[0].title


@pytest.mark.asyncio
async def test_cancel_relation(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test cancelling a relation."""
    # Create and accept relation
    relation = await CaseProgressService.create_relation(
        db=session,
        case_id=test_case.id,
        lawyer_id=test_lawyer.id,
        user_id=test_user.id,
    )
    await CaseProgressService.respond_to_relation(db=session, relation_id=relation.id, status="accepted")

    # Cancel
    updated = await CaseProgressService.cancel_relation(
        db=session,
        relation_id=relation.id,
        cancelled_by="user",
        cancellation_reason="已找到其他律师",
    )

    assert updated.status == "cancelled"
    assert updated.cancelled_by == "user"
    assert updated.cancellation_reason == "已找到其他律师"


@pytest.mark.asyncio
async def test_update_relation_status(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test updating relation status to in_progress and completed."""
    # Create and accept relation
    relation = await CaseProgressService.create_relation(
        db=session,
        case_id=test_case.id,
        lawyer_id=test_lawyer.id,
        user_id=test_user.id,
    )
    await CaseProgressService.respond_to_relation(db=session, relation_id=relation.id, status="accepted")

    # Update to in_progress
    updated = await CaseProgressService.update_relation_status(
        db=session,
        relation_id=relation.id,
        status="in_progress",
    )

    assert updated.status == "in_progress"

    # Update to completed
    updated = await CaseProgressService.update_relation_status(
        db=session,
        relation_id=relation.id,
        status="completed",
    )

    assert updated.status == "completed"
    assert updated.completed_at is not None


@pytest.mark.asyncio
async def test_create_milestone(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test creating a milestone."""
    milestone = await CaseProgressService.create_milestone(
        db=session,
        case_id=test_case.id,
        title="提交起诉状",
        description="在 2 月 28 日前提交起诉状至法院",
        milestone_type="deadline",
        created_by="lawyer",
        created_by_id=test_lawyer.id,
    )

    assert milestone.case_id == test_case.id
    assert milestone.title == "提交起诉状"
    assert milestone.milestone_type == "deadline"
    assert milestone.created_by == "lawyer"


@pytest.mark.asyncio
async def test_update_milestone_complete(session: AsyncSession, test_case: Case):
    """Test marking a milestone as completed."""
    # Create milestone
    milestone = await CaseProgressService.create_milestone(
        db=session,
        case_id=test_case.id,
        title="提交材料",
        milestone_type="document",
    )

    # Mark as completed
    updated = await CaseProgressService.update_milestone(
        db=session,
        milestone_id=milestone.id,
        is_completed=True,
    )

    assert updated.is_completed is True
    assert updated.completed_at is not None


@pytest.mark.asyncio
async def test_create_notification(session: AsyncSession, test_user: User, test_case: Case):
    """Test creating a notification."""
    notification = await CaseProgressService.create_notification(
        db=session,
        case_id=test_case.id,
        user_id=test_user.id,
        user_type="user",
        event_type=NotificationEventTypes.STATUS_CHANGE,
        title="案件状态更新",
        message="您的案件已进入新阶段",
    )

    assert notification.case_id == test_case.id
    assert notification.user_id == test_user.id
    assert notification.is_read is False


@pytest.mark.asyncio
async def test_mark_notification_read(session: AsyncSession, test_user: User, test_case: Case):
    """Test marking notification as read."""
    # Create notification
    notification = await CaseProgressService.create_notification(
        db=session,
        case_id=test_case.id,
        user_id=test_user.id,
        user_type="user",
        event_type=NotificationEventTypes.STATUS_CHANGE,
        title="Test",
        message="Test message",
    )

    # Mark as read
    count = await CaseProgressService.mark_notifications_as_read(
        db=session,
        notification_ids=[notification.id],
    )

    assert count == 1

    # Verify
    result = await session.execute(select(CaseNotification).where(CaseNotification.id == notification.id))
    updated = result.scalars().first()
    assert updated.is_read is True
    assert updated.read_at is not None


@pytest.mark.asyncio
async def test_mark_all_read_for_user(session: AsyncSession, test_user: User, test_case: Case):
    """Test marking all notifications as read for a user."""
    # Create multiple notifications
    await CaseProgressService.create_notification(
        db=session,
        case_id=test_case.id,
        user_id=test_user.id,
        user_type="user",
        event_type="test",
        title="Test 1",
        message="Message 1",
    )
    await CaseProgressService.create_notification(
        db=session,
        case_id=test_case.id,
        user_id=test_user.id,
        user_type="user",
        event_type="test",
        title="Test 2",
        message="Message 2",
    )

    # Mark all as read
    count = await CaseProgressService.mark_notifications_as_read(
        db=session,
        user_id=test_user.id,
        user_type="user",
    )

    assert count == 2


@pytest.mark.asyncio
async def test_get_unread_count(session: AsyncSession, test_user: User, test_case: Case):
    """Test getting unread notification count."""
    # Create notifications
    await CaseProgressService.create_notification(
        db=session,
        case_id=test_case.id,
        user_id=test_user.id,
        user_type="user",
        event_type="test",
        title="Test 1",
        message="Message 1",
    )
    await CaseProgressService.create_notification(
        db=session,
        case_id=test_case.id,
        user_id=test_user.id,
        user_type="user",
        event_type="test",
        title="Test 2",
        message="Message 2",
    )

    # Get unread count
    unread_count = await CaseProgressService.get_unread_count(session, test_user.id, "user")
    assert unread_count == 2

    # Mark one as read
    notifications = await CaseProgressService.get_notifications_for_user(session, test_user.id, "user")
    await CaseProgressService.mark_notifications_as_read(session, notification_ids=[notifications[0].id])

    # Verify count decreased
    unread_count = await CaseProgressService.get_unread_count(session, test_user.id, "user")
    assert unread_count == 1


@pytest.mark.asyncio
async def test_get_case_progress(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test getting comprehensive case progress."""
    # Create relation
    relation = await CaseProgressService.create_relation(
        db=session,
        case_id=test_case.id,
        lawyer_id=test_lawyer.id,
        user_id=test_user.id,
    )

    # Get progress
    progress = await CaseProgressService.get_case_progress(session, test_case.id)

    assert progress["case_id"] == test_case.id
    assert progress["progress_status"]["status"] == "pending"
    assert progress["progress_status"]["contacted_lawyers_count"] == 1
    assert progress["progress_status"]["accepted_lawyers_count"] == 0

    # Accept relation
    await CaseProgressService.respond_to_relation(db=session, relation_id=relation.id, status="accepted")

    # Get progress again
    progress = await CaseProgressService.get_case_progress(session, test_case.id)

    assert progress["progress_status"]["status"] == "accepted"
    assert progress["progress_status"]["accepted_lawyers_count"] == 1
    assert progress["progress_status"]["current_lawyer"] is not None
    assert progress["progress_status"]["current_lawyer"]["id"] == test_lawyer.id


@pytest.mark.asyncio
async def test_update_milestone(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test updating a milestone."""
    # Create milestone
    milestone = await CaseProgressService.create_milestone(
        db=session,
        case_id=test_case.id,
        title="Test Milestone",
        description="Test description",
        milestone_type="deadline",
        created_by="lawyer",
        created_by_id=test_lawyer.id,
    )

    # Update milestone
    updated = await CaseProgressService.update_milestone(
        db=session,
        milestone_id=milestone.id,
        title="Updated Title",
        description="Updated description",
    )

    assert updated.title == "Updated Title"
    assert updated.description == "Updated description"


@pytest.mark.asyncio
async def test_complete_milestone(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test marking a milestone as complete."""
    # Create milestone
    milestone = await CaseProgressService.create_milestone(
        db=session,
        case_id=test_case.id,
        title="Test Milestone",
        milestone_type="deadline",
        created_by="lawyer",
        created_by_id=test_lawyer.id,
    )

    assert milestone.is_completed is False
    assert milestone.completed_at is None

    # Complete milestone
    updated = await CaseProgressService.update_milestone(
        db=session,
        milestone_id=milestone.id,
        is_completed=True,
    )

    assert updated.is_completed is True
    assert updated.completed_at is not None


@pytest.mark.asyncio
async def test_get_overdue_milestones(session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case):
    """Test getting overdue milestones."""
    # Create overdue milestone
    await CaseProgressService.create_milestone(
        db=session,
        case_id=test_case.id,
        title="Overdue Milestone",
        milestone_type="deadline",
        due_date=datetime.now(UTC) - timedelta(days=1),  # Yesterday
        created_by="lawyer",
        created_by_id=test_lawyer.id,
    )

    # Create future milestone
    await CaseProgressService.create_milestone(
        db=session,
        case_id=test_case.id,
        title="Future Milestone",
        milestone_type="deadline",
        due_date=datetime.now(UTC) + timedelta(days=1),  # Tomorrow
        created_by="lawyer",
        created_by_id=test_lawyer.id,
    )

    # Get overdue milestones
    overdue = await CaseProgressService.get_overdue_milestones(session, test_case.id)

    assert len(overdue) == 1
    assert overdue[0].title == "Overdue Milestone"
    assert overdue[0].is_completed is False


@pytest.mark.asyncio
async def test_check_and_send_overdue_reminders(
    session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case
):
    """Test checking and sending overdue reminders."""
    # Create case-lawyer relation
    relation = await CaseProgressService.create_relation(
        db=session,
        case_id=test_case.id,
        lawyer_id=test_lawyer.id,
        user_id=test_user.id,
    )

    # Create overdue milestone
    overdue_milestone = await CaseProgressService.create_milestone(
        db=session,
        case_id=test_case.id,
        title="Overdue Milestone",
        milestone_type="deadline",
        due_date=datetime.now(UTC) - timedelta(days=1),
        created_by="lawyer",
        created_by_id=test_lawyer.id,
        case_lawyer_relation_id=relation.id,
    )

    # Check and send reminders
    reminder_count = await CaseProgressService.check_and_send_overdue_reminders(session)

    # Should send 2 reminders (one for lawyer, one for user)
    assert reminder_count == 2

    # Verify milestone is marked as reminder sent
    await session.refresh(overdue_milestone)
    assert overdue_milestone.is_reminder_sent is True

    # Verify notifications were created
    notifications = await CaseProgressService.get_notifications_for_user(session, test_lawyer.id, "lawyer")
    lawyer_notifications = [n for n in notifications if n.event_type == "milestone_overdue"]
    assert len(lawyer_notifications) == 1

    user_notifications = await CaseProgressService.get_notifications_for_user(session, test_user.id, "user")
    user_overdue_notifications = [n for n in user_notifications if n.event_type == "milestone_overdue"]
    assert len(user_overdue_notifications) == 1


@pytest.mark.asyncio
async def test_check_overdue_reminders_already_sent(
    session: AsyncSession, test_user: User, test_lawyer: Lawyer, test_case: Case
):
    """Test that overdue reminders are not sent twice."""
    # Create case-lawyer relation
    relation = await CaseProgressService.create_relation(
        db=session,
        case_id=test_case.id,
        lawyer_id=test_lawyer.id,
        user_id=test_user.id,
    )

    # Create overdue milestone with reminder already sent
    await CaseProgressService.create_milestone(
        db=session,
        case_id=test_case.id,
        title="Overdue Milestone",
        milestone_type="deadline",
        due_date=datetime.now(UTC) - timedelta(days=2),
        created_by="lawyer",
        created_by_id=test_lawyer.id,
        case_lawyer_relation_id=relation.id,
        is_reminder_sent=True,
    )

    # Check and send reminders - should not send any
    reminder_count = await CaseProgressService.check_and_send_overdue_reminders(session)

    assert reminder_count == 0
