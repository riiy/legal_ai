"""
API router for case progress tracking.

Provides endpoints for:
- Contacting lawyers
- Lawyer response to contact requests
- Case progress tracking
- Milestone management
- Notification management
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth_utils import get_current_user
from app.core.security import get_current_lawyer
from app.database import get_db
from app.models import Lawyer, User
from app.schemas.case_progress import (
    CaseLawyerRelationListResponse,
    CaseLawyerRelationRespond,
    CaseLawyerRelationResponse,
    CaseMilestoneCreate,
    CaseMilestoneResponse,
    CaseMilestoneUpdate,
    CaseNotificationListResponse,
    CaseNotificationResponse,
    CaseProgressResponse,
    ContactLawyerRequest,
    ContactLawyerResponse,
    NotificationMarkAsReadRequest,
)
from app.services.case_progress_service import CaseProgressService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/case-progress", tags=["case-progress"])


# =========== User Endpoints ===========


@router.post("/contact-lawyer", response_model=ContactLawyerResponse)
async def contact_lawyer(
    request: ContactLawyerRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """User contacts a lawyer for a case."""
    try:
        relation = await CaseProgressService.create_relation(
            db=db,
            case_id=request.case_id,
            lawyer_id=request.lawyer_id,
            user_id=current_user.id,
            request_message=request.message,
        )
        return {
            "success": True,
            "relation_id": relation.id,
            "message": "联系请求已发送，律师会尽快响应",
        }
    except Exception as e:
        logger.exception("Failed to contact lawyer")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/my-relations", response_model=CaseLawyerRelationListResponse)
async def get_my_relations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all case-lawyer relations for the current user."""
    relations = await CaseProgressService.get_relations_for_user(db, current_user.id, "user")
    return {
        "relations": [
            CaseLawyerRelationResponse(
                id=r.id,
                case_id=r.case_id,
                lawyer_id=r.lawyer_id,
                user_id=r.user_id,
                status=r.status,
                role=r.role,
                request_message=r.request_message,
                requested_at=r.requested_at,
                responded_at=r.responded_at,
                accepted_at=r.accepted_at,
                completed_at=r.completed_at,
                rejection_reason=r.rejection_reason,
                cancellation_reason=r.cancellation_reason,
                cancelled_by=r.cancelled_by,
                lawyer_name=r.lawyer.name,
                lawyer_firm=r.lawyer.law_firm,
                user_name=current_user.name,
            )
            for r in relations
        ],
        "total": len(relations),
    }


@router.get("/case/{case_id}/progress", response_model=CaseProgressResponse)
async def get_case_progress(
    case_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get comprehensive progress summary for a case."""
    try:
        progress = await CaseProgressService.get_case_progress(db, case_id)

        # Verify ownership
        if progress["case_status"] is None:
            raise HTTPException(status_code=404, detail="Case not found")

        return CaseProgressResponse(
            case_id=case_id,
            case_title=progress["case_title"],
            case_status=progress["case_status"],
            progress_status=progress["progress_status"],
            relations=[
                CaseLawyerRelationResponse(
                    id=r.id,
                    case_id=r.case_id,
                    lawyer_id=r.lawyer_id,
                    user_id=r.user_id,
                    status=r.status,
                    role=r.role,
                    request_message=r.request_message,
                    requested_at=r.requested_at,
                    responded_at=r.responded_at,
                    accepted_at=r.accepted_at,
                    completed_at=r.completed_at,
                    rejection_reason=r.rejection_reason,
                    cancellation_reason=r.cancellation_reason,
                    cancelled_by=r.cancelled_by,
                    lawyer_name=r.lawyer.name,
                    lawyer_firm=r.lawyer.law_firm,
                )
                for r in progress["relations"]
            ],
            milestones=[
                CaseMilestoneResponse(
                    id=m.id,
                    case_id=m.case_id,
                    case_lawyer_relation_id=m.case_lawyer_relation_id,
                    title=m.title,
                    description=m.description,
                    milestone_type=m.milestone_type,
                    due_date=m.due_date,
                    is_completed=m.is_completed,
                    is_reminder_sent=m.is_reminder_sent,
                    completed_at=m.completed_at,
                    created_by=m.created_by,
                    created_by_id=m.created_by_id,
                    created_at=m.created_at,
                    updated_at=m.updated_at,
                )
                for m in progress["milestones"]
            ],
            recent_notifications=[
                CaseNotificationResponse(
                    id=n.id,
                    case_id=n.case_id,
                    case_lawyer_relation_id=n.case_lawyer_relation_id,
                    user_id=n.user_id,
                    user_type=n.user_type,
                    event_type=n.event_type,
                    title=n.title,
                    message=n.message,
                    metadata=n.metadata,
                    is_read=n.is_read,
                    read_at=n.read_at,
                    sent_via_push=n.sent_via_push,
                    sent_via_email=n.sent_via_email,
                    sent_via_sms=n.sent_via_sms,
                    created_at=n.created_at,
                )
                for n in progress["recent_notifications"]
            ],
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.exception("Failed to get case progress")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/notifications", response_model=CaseNotificationListResponse)
async def get_notifications(
    unread_only: bool = Query(False),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get notifications for the current user."""
    notifications = await CaseProgressService.get_notifications_for_user(
        db, current_user.id, "user", limit=limit, unread_only=unread_only
    )
    unread_count = await CaseProgressService.get_unread_count(db, current_user.id, "user")

    return {
        "notifications": [
            CaseNotificationResponse(
                id=n.id,
                case_id=n.case_id,
                case_lawyer_relation_id=n.case_lawyer_relation_id,
                user_id=n.user_id,
                user_type=n.user_type,
                event_type=n.event_type,
                title=n.title,
                message=n.message,
                metadata=n.event_data,
                is_read=n.is_read,
                read_at=n.read_at,
                sent_via_push=n.sent_via_push,
                sent_via_email=n.sent_via_email,
                sent_via_sms=n.sent_via_sms,
                created_at=n.created_at,
            )
            for n in notifications
        ],
        "total": len(notifications),
        "unread_count": unread_count,
    }


@router.post("/notifications/read")
async def mark_notifications_read(
    request: NotificationMarkAsReadRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Mark notifications as read."""
    count = await CaseProgressService.mark_notifications_as_read(
        db,
        notification_ids=request.notification_ids,
        user_id=current_user.id if not request.notification_ids else None,
        user_type="user" if not request.notification_ids else None,
    )
    return {"marked_count": count}


# =========== Lawyer Endpoints ===========


@router.get("/lawyer/relations", response_model=CaseLawyerRelationListResponse)
async def get_lawyer_relations(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Get all case-lawyer relations for the current lawyer."""
    relations = await CaseProgressService.get_relations_for_user(db, current_lawyer.id, "lawyer")
    return {
        "relations": [
            CaseLawyerRelationResponse(
                id=r.id,
                case_id=r.case_id,
                lawyer_id=r.lawyer_id,
                user_id=r.user_id,
                status=r.status,
                role=r.role,
                request_message=r.request_message,
                requested_at=r.requested_at,
                responded_at=r.responded_at,
                accepted_at=r.accepted_at,
                completed_at=r.completed_at,
                rejection_reason=r.rejection_reason,
                cancellation_reason=r.cancellation_reason,
                cancelled_by=r.cancelled_by,
                lawyer_name=current_lawyer.name,
                lawyer_firm=current_lawyer.law_firm,
                user_name=r.user.name if r.user else "",
            )
            for r in relations
        ],
        "total": len(relations),
    }


@router.post("/lawyer/relations/{relation_id}/respond")
async def lawyer_respond_to_relation(
    relation_id: str,
    request: CaseLawyerRelationRespond,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Lawyer responds to a contact request."""
    try:
        relation = await CaseProgressService.respond_to_relation(
            db=db,
            relation_id=relation_id,
            status=request.status,
            rejection_reason=request.rejection_reason,
        )

        # Verify lawyer owns this relation
        if relation.lawyer_id != current_lawyer.id:
            raise HTTPException(status_code=403, detail="无权响应该请求")

        return {
            "success": True,
            "relation_id": relation.id,
            "status": relation.status,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/lawyer/relations/{relation_id}/status")
async def update_relation_status(
    relation_id: str,
    status: str,  # in_progress, completed
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Lawyer updates relation status."""
    try:
        relation = await CaseProgressService.update_relation_status(
            db=db,
            relation_id=relation_id,
            status=status,
        )

        # Verify lawyer owns this relation
        if relation.lawyer_id != current_lawyer.id:
            raise HTTPException(status_code=403, detail="无权更新该案件")

        return {
            "success": True,
            "relation_id": relation.id,
            "status": relation.status,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/lawyer/cases/{case_id}/milestones", response_model=CaseMilestoneResponse)
async def create_milestone(
    case_id: str,
    milestone: CaseMilestoneCreate,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Lawyer creates a milestone for a case."""
    try:
        created = await CaseProgressService.create_milestone(
            db=db,
            case_id=case_id,
            title=milestone.title,
            description=milestone.description,
            milestone_type=milestone.milestone_type,
            due_date=milestone.due_date,
            created_by="lawyer",
            created_by_id=current_lawyer.id,
        )
        return CaseMilestoneResponse(
            id=created.id,
            case_id=created.case_id,
            case_lawyer_relation_id=created.case_lawyer_relation_id,
            title=created.title,
            description=created.description,
            milestone_type=created.milestone_type,
            due_date=created.due_date,
            is_completed=created.is_completed,
            is_reminder_sent=created.is_reminder_sent,
            completed_at=created.completed_at,
            created_by=created.created_by,
            created_by_id=created.created_by_id,
            created_at=created.created_at,
            updated_at=created.updated_at,
        )
    except Exception as e:
        logger.exception("Failed to create milestone")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/lawyer/milestones/{milestone_id}", response_model=CaseMilestoneResponse)
async def update_milestone(
    milestone_id: str,
    milestone: CaseMilestoneUpdate,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Lawyer updates a milestone."""
    try:
        updated = await CaseProgressService.update_milestone(
            db=db,
            milestone_id=milestone_id,
            title=milestone.title,
            description=milestone.description,
            due_date=milestone.due_date,
            is_completed=milestone.is_completed,
        )
        return CaseMilestoneResponse(
            id=updated.id,
            case_id=updated.case_id,
            case_lawyer_relation_id=updated.case_lawyer_relation_id,
            title=updated.title,
            description=updated.description,
            milestone_type=updated.milestone_type,
            due_date=updated.due_date,
            is_completed=updated.is_completed,
            is_reminder_sent=updated.is_reminder_sent,
            completed_at=updated.completed_at,
            created_by=updated.created_by,
            created_by_id=updated.created_by_id,
            created_at=updated.created_at,
            updated_at=updated.updated_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Failed to update milestone")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/lawyer/milestones/{milestone_id}/complete", response_model=CaseMilestoneResponse)
async def mark_milestone_complete(
    milestone_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Lawyer marks a milestone as complete."""
    try:
        updated = await CaseProgressService.update_milestone(
            db=db,
            milestone_id=milestone_id,
            is_completed=True,
        )
        return CaseMilestoneResponse(
            id=updated.id,
            case_id=updated.case_id,
            case_lawyer_relation_id=updated.case_lawyer_relation_id,
            title=updated.title,
            description=updated.description,
            milestone_type=updated.milestone_type,
            due_date=updated.due_date,
            is_completed=updated.is_completed,
            is_reminder_sent=updated.is_reminder_sent,
            completed_at=updated.completed_at,
            created_by=updated.created_by,
            created_by_id=updated.created_by_id,
            created_at=updated.created_at,
            updated_at=updated.updated_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Failed to mark milestone complete")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/lawyer/notifications", response_model=CaseNotificationListResponse)
async def get_lawyer_notifications(
    unread_only: bool = Query(False),
    limit: int = Query(50, ge=1, le=100),
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Get notifications for the current lawyer."""
    notifications = await CaseProgressService.get_notifications_for_user(
        db, current_lawyer.id, "lawyer", limit=limit, unread_only=unread_only
    )
    unread_count = await CaseProgressService.get_unread_count(db, current_lawyer.id, "lawyer")

    return {
        "notifications": [
            CaseNotificationResponse(
                id=n.id,
                case_id=n.case_id,
                case_lawyer_relation_id=n.case_lawyer_relation_id,
                user_id=n.user_id,
                user_type=n.user_type,
                event_type=n.event_type,
                title=n.title,
                message=n.message,
                metadata=n.event_data,
                is_read=n.is_read,
                read_at=n.read_at,
                sent_via_push=n.sent_via_push,
                sent_via_email=n.sent_via_email,
                sent_via_sms=n.sent_via_sms,
                created_at=n.created_at,
            )
            for n in notifications
        ],
        "total": len(notifications),
        "unread_count": unread_count,
    }


@router.post("/lawyer/notifications/read")
async def mark_lawyer_notifications_read(
    request: NotificationMarkAsReadRequest,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
):
    """Mark lawyer notifications as read."""
    count = await CaseProgressService.mark_notifications_as_read(
        db,
        notification_ids=request.notification_ids,
        user_id=current_lawyer.id if not request.notification_ids else None,
        user_type="lawyer" if not request.notification_ids else None,
    )
    return {"marked_count": count}
