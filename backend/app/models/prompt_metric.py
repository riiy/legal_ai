"""
Prompt Metrics & Experiment Models

Stores per-request AI prompt metrics (quality, performance, cost)
and A/B experiment definitions.
"""

import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.database import Base, generate_uuid


class PromptMetric(Base):
    """
    Records metrics for a single AI prompt invocation.

    Collected via in-memory buffer and flushed to DB periodically
    to ensure zero impact on the AI request path.
    """

    __tablename__ = "prompt_metrics"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    request_id: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)

    # Optional associations (no FK constraints for batch INSERT performance)
    case_id: Mapped[str | None] = mapped_column(String, nullable=True)
    user_id: Mapped[str | None] = mapped_column(String, nullable=True)

    # Prompt identification
    prompt_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    prompt_version: Mapped[str] = mapped_column(String, nullable=False)

    # Performance metrics
    input_tokens: Mapped[int] = mapped_column(Integer, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    estimated_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    provider: Mapped[str | None] = mapped_column(String, nullable=True)
    model: Mapped[str | None] = mapped_column(String, nullable=True)

    # Quality metrics
    json_parse_success: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    json_repair_used: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    schema_validation_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_completeness: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Experiment metrics
    experiment_id: Mapped[str | None] = mapped_column(String, nullable=True)
    variant: Mapped[str | None] = mapped_column(String, nullable=True)

    # Error info
    error_type: Mapped[str | None] = mapped_column(String, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_success: Mapped[bool] = mapped_column(Boolean, default=True)

    # Debug sample (first 500 chars of raw output)
    raw_output_sample: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    def __repr__(self) -> str:
        return f"<PromptMetric(id={self.id}, type={self.prompt_type}, ver={self.prompt_version})>"


class PromptExperiment(Base):
    """
    Defines an A/B test experiment between two prompt versions.

    Traffic is split deterministically by user_id hash so each
    user always sees the same variant.
    """

    __tablename__ = "prompt_experiments"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    prompt_type: Mapped[str] = mapped_column(String, nullable=False)
    control_version: Mapped[str] = mapped_column(String, nullable=False)
    treatment_version: Mapped[str] = mapped_column(String, nullable=False)
    traffic_split: Mapped[float] = mapped_column(Float, default=0.5)
    status: Mapped[str] = mapped_column(String, default="draft")  # draft/running/completed/stopped
    min_sample_size: Mapped[int] = mapped_column(Integer, default=100)
    start_time: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    end_time: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    conclusion: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    def __repr__(self) -> str:
        return f"<PromptExperiment(id={self.id}, name={self.name}, status={self.status})>"
