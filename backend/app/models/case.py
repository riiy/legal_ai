import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base, generate_uuid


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
    analysis: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String, default="draft")
    total_tokens_used: Mapped[int] = mapped_column(Integer, default=0)
    total_points_cost: Mapped[int] = mapped_column(Integer, default=0)
    win_rate: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )

    user = relationship("User", back_populates="cases")
    comments = relationship("CaseComment", back_populates="case")
    lawyer_relations = relationship("CaseLawyerRelation", back_populates="case")
    milestones = relationship("CaseMilestone", back_populates="case")
    notifications = relationship("CaseNotification", back_populates="case")

    def __repr__(self) -> str:
        return f"<Case(id={self.id}, status={self.status})>"


class CaseTag(Base):
    """
    Hierarchical legal case tags/categories.
    Replaces the file-based cases_tags.md system.
    """

    __tablename__ = "case_tags"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False, index=True)
    origin_name: Mapped[str] = mapped_column(String, nullable=False)  # Stores "[1] Name"
    parent_id: Mapped[str | None] = mapped_column(String, ForeignKey("case_tags.id"), nullable=True, index=True)
    level: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Self-referential relationship
    parent = relationship("CaseTag", remote_side=[id], backref="children")

    def __repr__(self) -> str:
        return f"<CaseTag(id={self.id}, name={self.name})>"
