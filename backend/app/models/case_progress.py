"""
Case progress tracking database models.

Contains models for tracking case-lawyer relationships, milestones,
and notifications for the case progress tracking system.
"""

import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base, generate_uuid


class CaseLawyerRelation(Base):
    """
    Tracks the relationship between a case and a lawyer.

    Represents the lifecycle of a case from user contacting lawyers
    to selecting a primary lawyer and completing the service.
    """

    __tablename__ = "case_lawyer_relations"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("cases.id"), nullable=False, index=True)
    lawyer_id: Mapped[str] = mapped_column(String, ForeignKey("lawyers.id"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False, index=True)

    # Status machine: pending → accepted/rejected → in_progress → completed
    # Alternative paths: pending → cancelled (by user), accepted → cancelled (by either party)
    status: Mapped[str] = mapped_column(String, default="pending", index=True)
    # pending: User sent contact request, waiting for lawyer response
    # accepted: Lawyer accepted the case
    # rejected: Lawyer declined the case
    # cancelled: Case cancelled (by user before acceptance, or by either party after)
    # completed: Case service completed
    # in_progress: Lawyer is actively working on the case

    # Role type
    role: Mapped[str] = mapped_column(String, default="primary")  # primary, consulting

    # Request metadata
    request_message: Mapped[str | None] = mapped_column(Text, nullable=True)  # User's initial message to lawyer

    # Timestamps
    requested_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )  # When user sent request
    responded_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )  # When lawyer responded
    accepted_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Rejection/cancellation metadata
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    cancellation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    cancelled_by: Mapped[str | None] = mapped_column(String, nullable=True)  # 'user', 'lawyer', 'system'

    # Relationships
    case = relationship("Case", back_populates="lawyer_relations")
    lawyer = relationship("Lawyer", back_populates="case_relations")
    user = relationship("User", back_populates="case_relations")
    milestones = relationship("CaseMilestone", back_populates="case_lawyer_relation")
    notifications = relationship("CaseNotification", back_populates="case_lawyer_relation")

    def __repr__(self) -> str:
        return f"<CaseLawyerRelation(case_id={self.case_id}, lawyer_id={self.lawyer_id}, status={self.status})>"


class CaseMilestone(Base):
    """
    Key milestones and deadlines for a case.

    Tracks important dates and events in the case lifecycle.
    """

    __tablename__ = "case_milestones"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("cases.id"), nullable=False, index=True)
    case_lawyer_relation_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("case_lawyer_relations.id"), nullable=True, index=True
    )

    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Milestone type
    milestone_type: Mapped[str] = mapped_column(String, default="other")
    # Types: deadline, hearing, meeting, document, communication, status_change, other

    # Timing
    due_date: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    completed_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Status
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    is_reminder_sent: Mapped[bool] = mapped_column(Boolean, default=False)

    # Metadata
    created_by: Mapped[str] = mapped_column(String, default="system")  # 'user', 'lawyer', 'system'
    created_by_id: Mapped[str | None] = mapped_column(String, nullable=True)

    # Timestamps
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )

    # Relationships
    case = relationship("Case", back_populates="milestones")
    case_lawyer_relation = relationship("CaseLawyerRelation", back_populates="milestones")

    __table_args__ = (
        Index("idx_case_milestone_type", "case_id", "milestone_type"),
        Index("idx_due_date", "due_date", postgresql_where=due_date.isnot(None)),
    )

    def __repr__(self) -> str:
        return f"<CaseMilestone(case_id={self.case_id}, title={self.title}, due_date={self.due_date})>"


class CaseNotification(Base):
    """
    Notification log for case events.

    Tracks notifications sent to users and lawyers about case updates.
    """

    __tablename__ = "case_notifications"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("cases.id"), nullable=False, index=True)
    case_lawyer_relation_id: Mapped[str | None] = mapped_column(
        String, ForeignKey("case_lawyer_relations.id"), nullable=True, index=True
    )

    # Recipient
    user_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    user_type: Mapped[str] = mapped_column(String, nullable=False)  # 'user' or 'lawyer'

    # Event details
    event_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    # Types: status_change, new_message, deadline_approaching, document_uploaded,
    #        milestone_completed, lawyer_response, case_accepted, case_rejected

    title: Mapped[str] = mapped_column(String, nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)

    # Additional data (JSON for flexibility)
    event_data: Mapped[dict | None] = mapped_column(type_=Text, nullable=True)  # Stored as JSON string

    # Read status
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    read_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Delivery channels
    sent_via_push: Mapped[bool] = mapped_column(Boolean, default=True)
    sent_via_email: Mapped[bool] = mapped_column(Boolean, default=False)
    sent_via_sms: Mapped[bool] = mapped_column(Boolean, default=False)

    # Timestamps
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    # Relationships
    case = relationship("Case", back_populates="notifications")
    case_lawyer_relation = relationship("CaseLawyerRelation", back_populates="notifications")

    __table_args__ = (Index("idx_user_notifications", "user_type", "user_id", "is_read"),)

    def __repr__(self) -> str:
        return f"<CaseNotification(case_id={self.case_id}, user_id={self.user_id}, event_type={self.event_type})>"


# Add back-references to existing models (to be imported in their respective files)
# Case.lawyer_relations, Case.milestones, Case.notifications
# Lawyer.case_relations
# User.case_relations
# CaseLawyerRelation.milestones, CaseLawyerRelation.notifications
