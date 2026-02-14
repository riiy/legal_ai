from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


# System Settings Schemas
class SystemSettingBase(BaseModel):
    key: str
    value: Any
    type: str
    description: str | None = None
    is_active: bool = True


class SystemSettingResponse(SystemSettingBase):
    model_config = ConfigDict(from_attributes=True)
    created_at: datetime
    updated_at: datetime


class SettingUpdate(BaseModel):
    key: str
    value: Any
    description: str | None = None


class BulkSettingUpdate(BaseModel):
    settings: list[SettingUpdate]


class SystemSettingLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    admin_id: str | None
    key: str
    old_value: str | None
    new_value: str | None
    created_at: datetime


# Feedback Schemas
class FeedbackCreate(BaseModel):
    """Schema for creating feedback."""

    content: str = Field(..., min_length=10, max_length=2000, description="Feedback content")
    rating: int | None = Field(None, ge=1, le=5, description="Optional rating 1-5")


class FeedbackResponse(BaseModel):
    """Schema for feedback response."""

    id: str
    user_id: str | None = None
    lawyer_id: str | None = None
    content: str
    rating: int | None = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FeedbackListResponse(BaseModel):
    """Schema for feedback list response."""

    items: list[FeedbackResponse]
    total: int
    page: int
    page_size: int


class FeedbackStatusUpdate(BaseModel):
    """Schema for updating feedback status."""

    status: str = Field(..., pattern="^(new|read|archived)$", description="New status (new, read, archived)")


# Admin Dashboard Stats Schemas
class UserStatsSummary(BaseModel):
    total: int
    verified: int
    unverified: int
    new_week: int
    new_month: int


class LawyerStatsSummary(BaseModel):
    total: int
    verified: int
    unverified: int
    new_week: int
    new_month: int


class CaseStatsSummary(BaseModel):
    total: int
    draft: int
    analyzed: int
    completed: int
    new_week: int
    new_month: int


class PointsStatsSummary(BaseModel):
    total_issued: int
    total_spent: int
    circulating: int


class AdminStatsResponse(BaseModel):
    users: UserStatsSummary
    lawyers: LawyerStatsSummary
    cases: CaseStatsSummary
    points: PointsStatsSummary
