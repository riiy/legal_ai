from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ChatRequest(BaseModel):
    message: str


class CaseAnalysis(BaseModel):
    title: str | None = None
    summary: str
    analysis: str
    win_rate: str
    verdict_prediction: str
    detailed_verdict: str | None = None
    next_steps: list[str]
    legal_field: str
    success_justification: list[str]


class CaseBase(BaseModel):
    conversation: list[dict] = []
    evidence: list[dict] = []
    evidence_checklist: list[dict] = []
    analysis: dict | None = None
    win_rate: int | None = None
    total_points_cost: int | None = Field(0)
    status: str = "draft"

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    @field_validator("evidence_checklist", mode="before")
    @classmethod
    def set_evidence_checklist(cls, v: Any) -> list[dict]:
        return v or []


class CaseCreate(CaseBase):
    id: str | None = None  # Allow client to provide ID


class CaseResponse(CaseBase):
    id: str
    user_id: str
    created_at: datetime
    has_comments: bool = False
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CaseListResponse(BaseModel):
    cases: list[CaseResponse]
