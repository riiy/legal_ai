from pydantic import BaseModel, ConfigDict
from typing import Optional, Any, List
from datetime import datetime

class SystemSettingBase(BaseModel):
    key: str
    value: Any
    type: str
    description: Optional[str] = None
    is_active: bool = True

class SystemSettingResponse(SystemSettingBase):
    model_config = ConfigDict(from_attributes=True)
    created_at: datetime
    updated_at: datetime

class SettingUpdate(BaseModel):
    key: str
    value: Any
    description: Optional[str] = None

class BulkSettingUpdate(BaseModel):
    settings: List[SettingUpdate]

class SystemSettingLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    admin_id: Optional[str]
    key: str
    old_value: Optional[str]
    new_value: Optional[str]
    created_at: datetime
