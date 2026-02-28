"""
Schemas for case progress tracking.

Contains Pydantic models for request/response validation
for the case progress tracking system.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

# ============ CaseLawyerRelation Schemas ============


class CaseLawyerRelationBase(BaseModel):
    """Base schema for CaseLawyerRelation."""

    case_id: str
    lawyer_id: str
    user_id: str
    status: Literal["pending", "accepted", "rejected", "cancelled", "completed", "in_progress"] = "pending"
    role: Literal["primary", "consulting"] = "primary"
    request_message: str | None = None

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CaseLawyerRelationCreate(CaseLawyerRelationBase):
    """Schema for creating a new case-lawyer relation."""

    pass


class CaseLawyerRelationRespond(BaseModel):
    """Schema for lawyer responding to a contact request."""

    status: Literal["accepted", "rejected"]
    rejection_reason: str | None = None


class CaseLawyerRelationResponse(CaseLawyerRelationBase):
    """Schema for returning case-lawyer relation details."""

    id: str
    requested_at: datetime
    responded_at: datetime | None = None
    accepted_at: datetime | None = None
    completed_at: datetime | None = None
    rejection_reason: str | None = None
    cancellation_reason: str | None = None
    cancelled_by: str | None = None

    # Related data (optional, populated with joinedload)
    lawyer_name: str | None = None
    lawyer_firm: str | None = None
    user_name: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CaseLawyerRelationListResponse(BaseModel):
    """Schema for returning a list of case-lawyer relations."""

    relations: list[CaseLawyerRelationResponse]
    total: int


# ============ CaseMilestone Schemas ============


class CaseMilestoneBase(BaseModel):
    """Base schema for CaseMilestone."""

    case_id: str
    title: str
    description: str | None = None
    milestone_type: Literal["deadline", "hearing", "meeting", "document", "communication", "status_change", "other"] = (
        "other"
    )
    due_date: datetime | None = None
    created_by: Literal["user", "lawyer", "system"] = "system"

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CaseMilestoneCreate(CaseMilestoneBase):
    """Schema for creating a new case milestone."""

    pass


class CaseMilestoneUpdate(BaseModel):
    """Schema for updating a case milestone."""

    title: str | None = None
    description: str | None = None
    due_date: datetime | None = None
    is_completed: bool | None = None


class CaseMilestoneResponse(CaseMilestoneBase):
    """Schema for returning case milestone details."""

    id: str
    case_lawyer_relation_id: str | None = None
    is_completed: bool
    is_reminder_sent: bool
    completed_at: datetime | None = None
    created_by_id: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CaseMilestoneListResponse(BaseModel):
    """Schema for returning a list of case milestones."""

    milestones: list[CaseMilestoneResponse]
    total: int


# ============ CaseNotification Schemas ============


class CaseNotificationBase(BaseModel):
    """Base schema for CaseNotification."""

    case_id: str
    user_id: str
    user_type: Literal["user", "lawyer"]
    event_type: str
    title: str
    message: str

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CaseNotificationCreate(CaseNotificationBase):
    """Schema for creating a new notification."""

    event_data: dict | None = None
    sent_via_push: bool = True
    sent_via_email: bool = False
    sent_via_sms: bool = False


class CaseNotificationResponse(BaseModel):
    """Schema for returning notification details."""

    id: str
    case_id: str
    case_lawyer_relation_id: str | None = None
    user_id: str
    user_type: Literal["user", "lawyer"]
    event_type: str
    title: str
    message: str
    event_data: dict | None = None
    is_read: bool
    read_at: datetime | None = None
    sent_via_push: bool
    sent_via_email: bool
    sent_via_sms: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CaseNotificationListResponse(BaseModel):
    """Schema for returning a list of notifications."""

    notifications: list[CaseNotificationResponse]
    total: int
    unread_count: int


class NotificationMarkAsReadRequest(BaseModel):
    """Schema for marking notifications as read."""

    notification_ids: list[str] | None = None  # If None, mark all as read


# ============ Case Progress Summary Schemas ============


class LawyerBriefInfo(BaseModel):
    """Brief lawyer information for progress display."""

    id: str
    name: str
    law_firm: str
    phone: str | None = None
    specialties: list[str] | None = None


class CaseProgressStatus(BaseModel):
    """Summary of case progress status."""

    status: Literal["pending", "accepted", "rejected", "cancelled", "completed", "in_progress"]
    status_label: str
    status_description: str
    current_lawyer: LawyerBriefInfo | None = None
    contacted_lawyers_count: int = 0
    accepted_lawyers_count: int = 0
    milestones_count: int = 0
    upcoming_milestones_count: int = 0
    unread_notifications_count: int = 0


class CaseProgressResponse(BaseModel):
    """Comprehensive case progress response."""

    case_id: str
    case_title: str | None = None
    case_status: str  # draft, analyzing, analyzed, completed
    progress_status: CaseProgressStatus
    relations: list[CaseLawyerRelationResponse]
    milestones: list[CaseMilestoneResponse]
    recent_notifications: list[CaseNotificationResponse]

    model_config = ConfigDict(from_attributes=True)


# ============ Contact Lawyer Request Schemas ============


class ContactLawyerRequest(BaseModel):
    """Schema for user contacting a lawyer."""

    lawyer_id: str
    message: str | None = None  # Optional message to lawyer


class ContactLawyerResponse(BaseModel):
    """Response after contacting a lawyer."""

    success: bool
    relation_id: str
    message: str  # "联系请求已发送" etc.


# ============ Event Types for Notifications ============


class NotificationEventTypes:
    """Constants for notification event types."""

    STATUS_CHANGE = "status_change"
    LAWYER_RESPONSE = "lawyer_response"
    CASE_ACCEPTED = "case_accepted"
    CASE_REJECTED = "case_rejected"
    MILESTONE_CREATED = "milestone_created"
    MILESTONE_COMPLETED = "milestone_completed"
    DEADLINE_APPROACHING = "deadline_approaching"
    MILESTONE_OVERDUE = "milestone_overdue"
    DOCUMENT_UPLOADED = "document_uploaded"
    NEW_MESSAGE = "new_message"


# Status label mappings
STATUS_LABELS = {
    "pending": {"label": "待受理", "description": "已发送联系请求，等待律师响应"},
    "accepted": {"label": "已受理", "description": "律师已接受案件"},
    "rejected": {"label": "已拒绝", "description": "律师拒绝了请求"},
    "cancelled": {"label": "已取消", "description": "案件已取消"},
    "in_progress": {"label": "进行中", "description": "律师正在处理案件"},
    "completed": {"label": "已完成", "description": "案件服务已完成"},
}
