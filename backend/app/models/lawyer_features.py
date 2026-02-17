import datetime
from typing import Any

from sqlalchemy import (
    DateTime,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base, generate_uuid

# Try to import pgvector, but make it optional for testing
try:
    from pgvector.sqlalchemy import Vector  # type: ignore[import-untyped]

    PGVECTOR_AVAILABLE = True
except ImportError:
    Vector = None
    PGVECTOR_AVAILABLE = False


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
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )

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

    # 语义搜索 embedding (4096维，使用 Qwen3-Embedding-8B)
    embedding: Mapped[Any | None] = mapped_column(Vector(4096) if PGVECTOR_AVAILABLE else Text, nullable=True)

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), server_default=func.now()
    )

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
