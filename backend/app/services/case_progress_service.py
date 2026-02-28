"""
Case progress tracking service.

Handles business logic for case-lawyer relations, milestones, and notifications.
"""

import logging
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Case
from app.models.case_progress import CaseLawyerRelation, CaseMilestone, CaseNotification
from app.schemas.case_progress import STATUS_LABELS, NotificationEventTypes

logger = logging.getLogger(__name__)


class CaseProgressService:
    """Service for managing case progress tracking."""

    # ========== CaseLawyerRelation Methods ==========

    @staticmethod
    async def create_relation(
        db: AsyncSession,
        case_id: str,
        lawyer_id: str,
        user_id: str,
        request_message: str | None = None,
    ) -> CaseLawyerRelation:
        """Create a new case-lawyer relation (user contacts lawyer)."""
        relation = CaseLawyerRelation(
            case_id=case_id,
            lawyer_id=lawyer_id,
            user_id=user_id,
            request_message=request_message,
        )
        db.add(relation)
        await db.commit()
        await db.refresh(relation)

        # Create notification for lawyer
        await CaseProgressService.create_notification(
            db=db,
            case_id=case_id,
            case_lawyer_relation_id=relation.id,
            user_id=lawyer_id,
            user_type="lawyer",
            event_type=NotificationEventTypes.LAWYER_RESPONSE,
            title="新的案件联系请求",
            message="用户提交了案件联系请求，请查看并决定是否接受。",
        )

        return relation

    @staticmethod
    async def get_relation(db: AsyncSession, relation_id: str) -> CaseLawyerRelation | None:
        """Get a case-lawyer relation by ID."""
        result = await db.execute(
            select(CaseLawyerRelation)
            .options(
                selectinload(CaseLawyerRelation.case),
                selectinload(CaseLawyerRelation.lawyer),
                selectinload(CaseLawyerRelation.user),
            )
            .where(CaseLawyerRelation.id == relation_id)
        )
        return result.scalars().first()

    @staticmethod
    async def get_relations_for_case(db: AsyncSession, case_id: str) -> list[CaseLawyerRelation]:
        """Get all relations for a case."""
        result = await db.execute(
            select(CaseLawyerRelation)
            .options(selectinload(CaseLawyerRelation.lawyer), selectinload(CaseLawyerRelation.user))
            .where(CaseLawyerRelation.case_id == case_id)
            .order_by(CaseLawyerRelation.requested_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_relations_for_user(db: AsyncSession, user_id: str, user_type: str) -> list[CaseLawyerRelation]:
        """Get all relations for a user or lawyer."""
        if user_type == "user":
            result = await db.execute(
                select(CaseLawyerRelation)
                .options(selectinload(CaseLawyerRelation.case), selectinload(CaseLawyerRelation.lawyer))
                .where(CaseLawyerRelation.user_id == user_id)
                .order_by(CaseLawyerRelation.requested_at.desc())
            )
        else:  # lawyer
            result = await db.execute(
                select(CaseLawyerRelation)
                .options(selectinload(CaseLawyerRelation.case), selectinload(CaseLawyerRelation.user))
                .where(CaseLawyerRelation.lawyer_id == user_id)
                .order_by(CaseLawyerRelation.requested_at.desc())
            )
        return list(result.scalars().all())

    @staticmethod
    async def respond_to_relation(
        db: AsyncSession,
        relation_id: str,
        status: str,  # "accepted" or "rejected"
        rejection_reason: str | None = None,
    ) -> CaseLawyerRelation:
        """Lawyer responds to a contact request."""
        result = await db.execute(select(CaseLawyerRelation).where(CaseLawyerRelation.id == relation_id))
        relation = result.scalars().first()

        if not relation:
            raise ValueError("CaseLawyerRelation not found")

        if relation.status != "pending":
            raise ValueError("Relation is not in pending status")

        # Update relation
        relation.status = status
        relation.responded_at = datetime.now(UTC)

        if status == "accepted":
            relation.accepted_at = datetime.now(UTC)
            # Create milestone for case acceptance
            await CaseProgressService.create_milestone(
                db=db,
                case_id=relation.case_id,
                case_lawyer_relation_id=relation.id,
                title="律师接受案件",
                description=f"{relation.lawyer.name} 律师已接受您的案件",
                milestone_type="status_change",
                created_by="lawyer",
                created_by_id=relation.lawyer_id,
            )
            # Create notification for user
            await CaseProgressService.create_notification(
                db=db,
                case_id=relation.case_id,
                case_lawyer_relation_id=relation.id,
                user_id=relation.user_id,
                user_type="user",
                event_type=NotificationEventTypes.CASE_ACCEPTED,
                title="律师已接受案件",
                message=f"{relation.lawyer.name} 律师已接受您的案件，将尽快与您联系。",
            )

        elif status == "rejected":
            relation.rejection_reason = rejection_reason
            # Create notification for user
            await CaseProgressService.create_notification(
                db=db,
                case_id=relation.case_id,
                case_lawyer_relation_id=relation.id,
                user_id=relation.user_id,
                user_type="user",
                event_type=NotificationEventTypes.CASE_REJECTED,
                title="律师拒绝了请求",
                message=f"{relation.lawyer.name} 律师暂时无法接受您的案件。{rejection_reason or ''}",
            )

        db.add(relation)
        await db.commit()
        await db.refresh(relation)
        return relation

    @staticmethod
    async def cancel_relation(
        db: AsyncSession,
        relation_id: str,
        cancelled_by: str,  # "user" or "lawyer"
        cancellation_reason: str | None = None,
    ) -> CaseLawyerRelation:
        """Cancel a case-lawyer relation."""
        result = await db.execute(select(CaseLawyerRelation).where(CaseLawyerRelation.id == relation_id))
        relation = result.scalars().first()

        if not relation:
            raise ValueError("CaseLawyerRelation not found")

        if relation.status in ("completed", "cancelled"):
            raise ValueError("Relation is already completed or cancelled")

        relation.status = "cancelled"
        relation.cancelled_by = cancelled_by
        relation.cancellation_reason = cancellation_reason

        # Notify the other party
        other_party_id = relation.user_id if cancelled_by == "lawyer" else relation.lawyer_id
        other_party_type = "user" if cancelled_by == "lawyer" else "lawyer"

        await CaseProgressService.create_notification(
            db=db,
            case_id=relation.case_id,
            case_lawyer_relation_id=relation.id,
            user_id=other_party_id,
            user_type=other_party_type,
            event_type=NotificationEventTypes.STATUS_CHANGE,
            title="案件已取消",
            message=f"案件已被{cancelled_by}取消。{cancellation_reason or ''}",
        )

        db.add(relation)
        await db.commit()
        await db.refresh(relation)
        return relation

    @staticmethod
    async def update_relation_status(
        db: AsyncSession,
        relation_id: str,
        status: str,  # "in_progress", "completed"
    ) -> CaseLawyerRelation:
        """Update relation status (for lawyer)."""
        result = await db.execute(select(CaseLawyerRelation).where(CaseLawyerRelation.id == relation_id))
        relation = result.scalars().first()

        if not relation:
            raise ValueError("CaseLawyerRelation not found")

        old_status = relation.status
        relation.status = status

        if status == "completed":
            relation.completed_at = datetime.now(UTC)
            await CaseProgressService.create_milestone(
                db=db,
                case_id=relation.case_id,
                case_lawyer_relation_id=relation.id,
                title="案件服务完成",
                description="案件服务已完成",
                milestone_type="status_change",
                created_by="system",
            )

        # Create notification for user
        await CaseProgressService.create_notification(
            db=db,
            case_id=relation.case_id,
            case_lawyer_relation_id=relation.id,
            user_id=relation.user_id,
            user_type="user",
            event_type=NotificationEventTypes.STATUS_CHANGE,
            title="案件状态更新",
            message=f"案件状态已更新为：{STATUS_LABELS.get(status, {}).get('label', status)}",
            metadata={"old_status": old_status, "new_status": status},
        )

        db.add(relation)
        await db.commit()
        await db.refresh(relation)
        return relation

    # ========== CaseMilestone Methods ==========

    @staticmethod
    async def create_milestone(
        db: AsyncSession,
        case_id: str,
        title: str,
        description: str | None = None,
        milestone_type: str = "other",
        due_date: datetime | None = None,
        case_lawyer_relation_id: str | None = None,
        created_by: str = "system",
        created_by_id: str | None = None,
        is_reminder_sent: bool = False,
    ) -> CaseMilestone:
        """Create a new case milestone."""
        milestone = CaseMilestone(
            case_id=case_id,
            title=title,
            description=description,
            milestone_type=milestone_type,
            due_date=due_date,
            case_lawyer_relation_id=case_lawyer_relation_id,
            created_by=created_by,
            created_by_id=created_by_id,
            is_reminder_sent=is_reminder_sent,
        )
        db.add(milestone)
        await db.commit()
        await db.refresh(milestone)
        return milestone

    @staticmethod
    async def get_milestones_for_case(db: AsyncSession, case_id: str) -> list[CaseMilestone]:
        """Get all milestones for a case."""
        result = await db.execute(
            select(CaseMilestone).where(CaseMilestone.case_id == case_id).order_by(CaseMilestone.due_date.nullslast())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_overdue_milestones(db: AsyncSession, case_id: str | None = None) -> list[CaseMilestone]:
        """Get overdue milestones (past due date and not completed)."""
        query = select(CaseMilestone).where(
            CaseMilestone.due_date.is_not(None),
            CaseMilestone.due_date < datetime.now(UTC),
            CaseMilestone.is_completed.is_(False),
        )
        if case_id:
            query = query.where(CaseMilestone.case_id == case_id)
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def update_milestone(
        db: AsyncSession,
        milestone_id: str,
        title: str | None = None,
        description: str | None = None,
        due_date: datetime | None = None,
        is_completed: bool | None = None,
    ) -> CaseMilestone:
        """Update a milestone."""
        result = await db.execute(select(CaseMilestone).where(CaseMilestone.id == milestone_id))
        milestone = result.scalars().first()

        if not milestone:
            raise ValueError("Milestone not found")

        if title is not None:
            milestone.title = title
        if description is not None:
            milestone.description = description
        if due_date is not None:
            milestone.due_date = due_date
        if is_completed is not None:
            milestone.is_completed = is_completed
            if is_completed and milestone.completed_at is None:
                milestone.completed_at = datetime.now(UTC)

        db.add(milestone)
        await db.commit()
        await db.refresh(milestone)
        return milestone

    # ========== CaseNotification Methods ==========

    @staticmethod
    async def create_notification(
        db: AsyncSession,
        case_id: str,
        user_id: str,
        user_type: str,
        event_type: str,
        title: str,
        message: str,
        case_lawyer_relation_id: str | None = None,
        metadata: dict | None = None,
        sent_via_push: bool = True,
        sent_via_email: bool = False,
        sent_via_sms: bool = False,
    ) -> CaseNotification:
        """Create a new notification."""
        import json

        notification = CaseNotification(
            case_id=case_id,
            case_lawyer_relation_id=case_lawyer_relation_id,
            user_id=user_id,
            user_type=user_type,
            event_type=event_type,
            title=title,
            message=message,
            event_data=json.dumps(metadata) if metadata else None,
            sent_via_push=sent_via_push,
            sent_via_email=sent_via_email,
            sent_via_sms=sent_via_sms,
        )
        db.add(notification)
        await db.commit()
        await db.refresh(notification)
        return notification

    @staticmethod
    async def get_notifications_for_user(
        db: AsyncSession,
        user_id: str,
        user_type: str,
        limit: int = 50,
        unread_only: bool = False,
    ) -> list[CaseNotification]:
        """Get notifications for a user or lawyer."""
        query = select(CaseNotification).where(
            CaseNotification.user_id == user_id,
            CaseNotification.user_type == user_type,
        )
        if unread_only:
            query = query.where(CaseNotification.is_read.is_(False))
        query = query.order_by(CaseNotification.created_at.desc()).limit(limit)

        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def mark_notifications_as_read(
        db: AsyncSession,
        notification_ids: list[str] | None = None,
        user_id: str | None = None,
        user_type: str | None = None,
    ) -> int:
        """Mark notifications as read."""
        if notification_ids:
            # Mark specific notifications
            result = await db.execute(select(CaseNotification).where(CaseNotification.id.in_(notification_ids)))
            notifications = result.scalars().all()
            count = 0
            for notification in notifications:
                if not notification.is_read:
                    notification.is_read = True
                    notification.read_at = datetime.now(UTC)
                    count += 1
            await db.commit()
            return count
        elif user_id and user_type:
            # Mark all for user
            result = await db.execute(
                select(CaseNotification).where(
                    CaseNotification.user_id == user_id,
                    CaseNotification.user_type == user_type,
                    CaseNotification.is_read.is_(False),
                )
            )
            notifications = result.scalars().all()
            for notification in notifications:
                notification.is_read = True
                notification.read_at = datetime.now(UTC)
            await db.commit()
            return len(notifications)
        return 0

    @staticmethod
    async def get_unread_count(db: AsyncSession, user_id: str, user_type: str) -> int:
        """Get count of unread notifications."""
        result = await db.execute(
            select(CaseNotification).where(
                CaseNotification.user_id == user_id,
                CaseNotification.user_type == user_type,
                CaseNotification.is_read.is_(False),
            )
        )
        return len(result.scalars().all())

    @staticmethod
    async def check_and_send_overdue_reminders(db: AsyncSession) -> int:
        """Check for overdue milestones and send reminder notifications."""
        from app.schemas.case_progress import NotificationEventTypes

        overdue_milestones = await CaseProgressService.get_overdue_milestones(db)
        reminder_count = 0

        for milestone in overdue_milestones:
            # Skip if reminder already sent
            if milestone.is_reminder_sent:
                continue

            # Get the case-lawyer relation to find the lawyer
            relation = None
            if milestone.case_lawyer_relation_id:
                relation_result = await db.execute(
                    select(CaseLawyerRelation).where(CaseLawyerRelation.id == milestone.case_lawyer_relation_id)
                )
                relation = relation_result.scalars().first()

            # Create notification for lawyer
            if relation and relation.lawyer_id:
                await CaseProgressService.create_notification(
                    db=db,
                    case_id=milestone.case_id,
                    case_lawyer_relation_id=milestone.case_lawyer_relation_id,
                    user_id=relation.lawyer_id,
                    user_type="lawyer",
                    event_type=NotificationEventTypes.MILESTONE_OVERDUE,
                    title="里程碑已逾期",
                    message=f"里程碑「{milestone.title}」已过期，请尽快处理。",
                    metadata={
                        "milestone_id": milestone.id,
                        "milestone_title": milestone.title,
                        "due_date": milestone.due_date.isoformat() if milestone.due_date else None,
                    },
                )
                reminder_count += 1

            # Create notification for user (case owner)
            case_result = await db.execute(select(Case).where(Case.id == milestone.case_id))
            case = case_result.scalars().first()
            if case:
                await CaseProgressService.create_notification(
                    db=db,
                    case_id=milestone.case_id,
                    case_lawyer_relation_id=milestone.case_lawyer_relation_id,
                    user_id=case.user_id,
                    user_type="user",
                    event_type=NotificationEventTypes.MILESTONE_OVERDUE,
                    title="里程碑逾期提醒",
                    message=f"案件中的里程碑「{milestone.title}」已逾期。",
                    metadata={
                        "milestone_id": milestone.id,
                        "milestone_title": milestone.title,
                    },
                )
                reminder_count += 1

            # Mark reminder as sent
            milestone.is_reminder_sent = True

        if reminder_count > 0:
            await db.commit()

        return reminder_count

    # ========== Progress Summary Methods ==========

    @staticmethod
    async def get_case_progress(db: AsyncSession, case_id: str) -> dict:
        """Get comprehensive progress summary for a case."""
        # Get case
        case_result = await db.execute(select(Case).where(Case.id == case_id))
        case = case_result.scalars().first()

        if not case:
            raise ValueError("Case not found")

        # Get relations
        relations = await CaseProgressService.get_relations_for_case(db, case_id)

        # Get milestones
        milestones = await CaseProgressService.get_milestones_for_case(db, case_id)

        # Get recent notifications (for case owner)
        notifications = await CaseProgressService.get_notifications_for_user(db, case.user_id, "user", limit=10)

        # Determine overall status
        accepted_relations = [r for r in relations if r.status == "accepted"]
        pending_relations = [r for r in relations if r.status == "pending"]

        if accepted_relations:
            overall_status = "accepted"
            current_lawyer = accepted_relations[0].lawyer
        elif pending_relations:
            overall_status = "pending"
            current_lawyer = None
        else:
            overall_status = "draft"
            current_lawyer = None

        return {
            "case_id": case_id,
            "case_title": None,  # Can be derived from conversation
            "case_status": case.status,
            "progress_status": {
                "status": overall_status,
                "status_label": STATUS_LABELS.get(overall_status, {}).get("label", overall_status),
                "status_description": STATUS_LABELS.get(overall_status, {}).get("description", ""),
                "current_lawyer": {
                    "id": current_lawyer.id,
                    "name": current_lawyer.name,
                    "law_firm": current_lawyer.law_firm,
                    "phone": current_lawyer.phone,
                    "specialties": current_lawyer.specialties,
                }
                if current_lawyer
                else None,
                "contacted_lawyers_count": len(relations),
                "accepted_lawyers_count": len(accepted_relations),
                "milestones_count": len(milestones),
                "upcoming_milestones_count": len([m for m in milestones if not m.is_completed and m.due_date]),
                "unread_notifications_count": await CaseProgressService.get_unread_count(db, case.user_id, "user"),
            },
            "relations": relations,
            "milestones": milestones,
            "recent_notifications": notifications,
        }
