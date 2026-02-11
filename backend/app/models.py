"""
Core database models for the AI Legal consultation platform.

Contains models for users, lawyers, admins, cases, email logs,
system settings, lawyer leads, classic cases, and feedback.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy import Integer, String, Boolean, ForeignKey, DateTime, JSON, Float, Date, Text
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from app.database import Base, generate_uuid
import datetime

# Try to import pgvector, but make it optional for testing
try:
    from pgvector.sqlalchemy import Vector
    PGVECTOR_AVAILABLE = True
except ImportError:
    Vector = None
    PGVECTOR_AVAILABLE = False


class IPRateLimit(Base):
    """IP-based rate limiting for verification code requests."""
    __tablename__ = "ip_rate_limits"

    ip: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    request_count: Mapped[int] = mapped_column(Integer, default=0)
    last_request_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())


class User(Base):
    """
    Platform user who submits cases for AI analysis.

    Users earn points through registration, referrals, and daily check-ins.
    Points are consumed for AI case analysis.
    """
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Email Verification Fields
    is_email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    email_verification_code: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    email_verification_expires_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_verification_sent_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    cases = relationship("Case", back_populates="user")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email})>"


class Lawyer(Base):
    """
    Lawyer who browses the case pool and unlocks case details with points.

    Lawyers earn points through registration (+1000), referrals, and recharging.
    Points are consumed to unlock case details and contact information.
    """
    __tablename__ = "lawyers"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    law_firm: Mapped[str] = mapped_column(String, nullable=False)
    license_number: Mapped[str] = mapped_column(String, nullable=False)
    specialties: Mapped[list] = mapped_column(JSON().with_variant(JSONB, "postgresql"), nullable=False)
    phone: Mapped[str] = mapped_column(String, nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    rating: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    case_count: Mapped[int] = mapped_column(Integer, default=0)
    experience: Mapped[int] = mapped_column(Integer, default=0)
    win_rate: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    location: Mapped[Optional[str]] = mapped_column(String, nullable=True, index=True)
    introduction: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    tags: Mapped[list] = mapped_column(JSON().with_variant(JSONB, "postgresql"), default=list)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now(), index=True)

    # Email Verification Fields
    is_email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    email_verification_code: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    email_verification_expires_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_verification_sent_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    classic_cases = relationship("LawyerClassicCase", back_populates="lawyer")

    def __repr__(self) -> str:
        return f"<Lawyer(id={self.id}, email={self.email}, verified={self.verified})>"


class Case(Base):
    """
    Legal case submitted by a user for AI analysis.

    Tracks conversation history, evidence, AI analysis results,
    and the points consumed for the analysis.
    """
    __tablename__ = "cases"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    conversation: Mapped[list] = mapped_column(JSON, default=list)
    evidence: Mapped[list] = mapped_column(JSON, default=list)
    evidence_checklist: Mapped[list] = mapped_column(JSON, default=list)
    analysis: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String, default="draft")
    total_tokens_used: Mapped[int] = mapped_column(Integer, default=0)
    total_points_cost: Mapped[int] = mapped_column(Integer, default=0)
    win_rate: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", back_populates="cases")
    comments = relationship("CaseComment", back_populates="case")

    def __repr__(self) -> str:
        return f"<Case(id={self.id}, status={self.status})>"


class Admin(Base):
    """System administrator with access to management dashboard."""
    __tablename__ = "admins"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    def __repr__(self) -> str:
        return f"<Admin(id={self.id}, email={self.email})>"


class EmailLog(Base):
    """Audit log for sent emails with retry tracking."""
    __tablename__ = "email_logs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    recipient: Mapped[str] = mapped_column(String, nullable=False, index=True)
    subject: Mapped[str] = mapped_column(String, nullable=False)
    body_type: Mapped[str] = mapped_column(String, nullable=False)  # html or text
    status: Mapped[str] = mapped_column(String, nullable=False)  # SENT, FAILED, RETRYING
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())


class SystemSetting(Base):
    """
    Dynamic system configuration stored in the database.

    Values are stored as strings and cast to the appropriate type
    (int, float, bool, string, json) when read.
    """
    __tablename__ = "system_settings"

    key: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    value: Mapped[str] = mapped_column(String, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)  # 'int', 'float', 'bool', 'string', 'json'
    description: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())


class SystemSettingLog(Base):
    """Audit log for system setting changes."""
    __tablename__ = "system_setting_logs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    admin_id: Mapped[Optional[str]] = mapped_column(String, nullable=True, index=True)
    key: Mapped[str] = mapped_column(String, nullable=False, index=True)
    old_value: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    new_value: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class LawyerLead(Base):
    """
    Tracks lawyer interest in user cases.

    Created when a case appears in a lawyer's case pool feed.
    Status progresses: new -> viewed -> unlocked.
    """
    __tablename__ = "lawyer_leads"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    case_id: Mapped[str] = mapped_column(String, ForeignKey("cases.id"), nullable=False, index=True)
    lawyer_id: Mapped[str] = mapped_column(String, ForeignKey("lawyers.id"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String, default="new", index=True)  # new, viewed, unlocked
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    case = relationship("Case")
    lawyer = relationship("Lawyer")
    user = relationship("User")


class LawyerClassicCase(Base):
    """
    Showcase case published by a lawyer to demonstrate expertise.

    Includes an embedding vector for semantic search matching
    against user cases.
    """
    __tablename__ = "lawyer_classic_cases"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    lawyer_id: Mapped[str] = mapped_column(String, ForeignKey("lawyers.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    summary: Mapped[str] = mapped_column(String, nullable=False)
    case_type: Mapped[str] = mapped_column(String, nullable=False)
    client_demand: Mapped[str] = mapped_column(String, nullable=False)
    final_result: Mapped[str] = mapped_column(String, nullable=False)

    # 语义搜索 embedding (1024维，使用 text-embedding-v4)
    embedding: Mapped[Optional[Any]] = mapped_column(
        Vector(1024) if PGVECTOR_AVAILABLE else Text,
        nullable=True
    )

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    lawyer = relationship("Lawyer", back_populates="classic_cases")

    def get_searchable_text(self) -> str:
        """Combine relevant fields into text for embedding generation."""
        parts = []
        if self.title:
            parts.append(f"案件标题: {self.title}")
        if self.case_type:
            parts.append(f"案件类型: {self.case_type}")
        if self.summary:
            parts.append(f"案件简介: {self.summary}")
        if self.client_demand:
            parts.append(f"客户诉求: {self.client_demand}")
        if self.final_result:
            parts.append(f"处理结果: {self.final_result}")
        return "\n".join(parts)


class Feedback(Base):
    """User or lawyer feedback submitted through the platform."""
    __tablename__ = "feedbacks"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    user_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("users.id"), nullable=True, index=True)
    lawyer_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("lawyers.id"), nullable=True, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # 1-5
    status: Mapped[str] = mapped_column(String, default="new")  # new, read, archived
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", backref="feedbacks")
    lawyer = relationship("Lawyer", backref="feedbacks")


# Import other models here to ensure they are registered with Base
# This prevents "failed to locate a name" errors during mapper initialization
from app.case_comment_models import CaseComment
from app.point_models import (
    UserPointAccount, LawyerPointAccount, PointTransaction,
    InvitationCode, InvitationUsage, DailyCheckin,
    CasePointUsage, LawyerCaseAccess
)
from app.legal_case_models import LegalCase
