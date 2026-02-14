import datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base, generate_uuid


class IPRateLimit(Base):
    """IP-based rate limiting for verification code requests."""

    __tablename__ = "ip_rate_limits"

    ip: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    request_count: Mapped[int] = mapped_column(Integer, default=0)
    last_request_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )


class EmailLog(Base):
    """Audit log for sent emails with retry tracking."""

    __tablename__ = "email_logs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    recipient: Mapped[str] = mapped_column(String, nullable=False, index=True)
    subject: Mapped[str] = mapped_column(String, nullable=False)
    body_type: Mapped[str] = mapped_column(String, nullable=False)  # html or text
    status: Mapped[str] = mapped_column(String, nullable=False)  # SENT, FAILED, RETRYING
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )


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
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )


class SystemSettingLog(Base):
    """Audit log for system setting changes."""

    __tablename__ = "system_setting_logs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    admin_id: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    key: Mapped[str] = mapped_column(String, nullable=False, index=True)
    old_value: Mapped[str | None] = mapped_column(String, nullable=True)
    new_value: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Feedback(Base):
    """User or lawyer feedback submitted through the platform."""

    __tablename__ = "feedbacks"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    user_id: Mapped[str | None] = mapped_column(String, ForeignKey("users.id"), nullable=True, index=True)
    lawyer_id: Mapped[str | None] = mapped_column(String, ForeignKey("lawyers.id"), nullable=True, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    rating: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 1-5
    status: Mapped[str] = mapped_column(String, default="new")  # new, read, archived
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )

    user = relationship("User", backref="feedbacks")
    lawyer = relationship("Lawyer", backref="feedbacks")
