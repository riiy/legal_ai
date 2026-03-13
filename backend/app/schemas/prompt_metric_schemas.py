"""
Pydantic schemas for Prompt Metrics API endpoints.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

# ── Request Schemas ──────────────────────────────────────────────────────


class MetricsOverviewRequest(BaseModel):
    hours_back: int = Field(24, ge=1, le=720, description="Hours to look back")


class MetricsTrendRequest(BaseModel):
    prompt_type: str | None = None
    hours_back: int = Field(24, ge=1, le=720)


class VersionCompareRequest(BaseModel):
    prompt_type: str
    days_back: int = Field(7, ge=1, le=90)


class QualityReportRequest(BaseModel):
    prompt_type: str | None = None
    hours_back: int = Field(24, ge=1, le=720)
    limit: int = Field(50, ge=1, le=200)


class CreateExperimentRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    prompt_type: str
    control_version: str
    treatment_version: str
    traffic_split: float = Field(0.5, ge=0.0, le=1.0)
    min_sample_size: int = Field(100, ge=10, le=10000)


# ── Response Schemas ─────────────────────────────────────────────────────


class MetricsGroupResponse(BaseModel):
    prompt_type: str
    prompt_version: str
    total_requests: int
    success_rate: float
    avg_latency_ms: float
    total_tokens: int
    total_cost_usd: float
    avg_schema_score: float
    avg_completeness: float


class FlusherStatsResponse(BaseModel):
    total_flushed: int
    flush_errors: int
    buffer_size: int
    buffer_overflow_count: int


class MetricsOverviewResponse(BaseModel):
    hours_back: int
    groups: list[MetricsGroupResponse]
    flusher_stats: FlusherStatsResponse


class TrendBucketResponse(BaseModel):
    bucket: str | None
    total: int
    success: int
    failed: int
    avg_latency_ms: float
    total_tokens: int
    total_cost_usd: float


class VersionCompareResponse(BaseModel):
    prompt_version: str
    sample_count: int
    avg_latency_ms: float
    json_success_rate: float
    avg_schema_score: float
    avg_completeness: float
    avg_cost_usd: float
    avg_tokens: float


class ExperimentResponse(BaseModel):
    id: str
    name: str
    prompt_type: str
    control_version: str
    treatment_version: str
    traffic_split: float
    status: str
    min_sample_size: int
    start_time: str | None
    end_time: str | None
    conclusion: dict | None
    created_at: str | None
