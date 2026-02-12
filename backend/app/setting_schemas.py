from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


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
