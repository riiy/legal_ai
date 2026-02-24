from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.auth import Token
from app.schemas.lawyer import LawyerResponse
from app.schemas.user import UserResponse


class AdminResponse(BaseModel):
    id: str
    email: EmailStr
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminAuthResponse(BaseModel):
    admin: AdminResponse
    session: Token


class AuthResponse(BaseModel):
    user: UserResponse | None = None
    lawyer: LawyerResponse | None = None
    session: Token


class AdminUserResponse(BaseModel):
    id: str
    email: EmailStr
    name: str
    is_email_verified: bool = Field(alias="isEmailVerified")
    created_at: datetime
    updated_at: datetime | None = None
    case_count: int = 0

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class AdminUserListResponse(BaseModel):
    users: list[AdminUserResponse]
    total: int
    page: int
    page_size: int


class AdminCaseResponse(BaseModel):
    id: str
    user_id: str
    user_email: str | None = None
    user_name: str | None = None
    status: str
    win_rate: int | None = None
    total_points_cost: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class AdminCaseListResponse(BaseModel):
    cases: list[AdminCaseResponse]
    total: int
    page: int
    page_size: int


class AdminCaseStatusUpdate(BaseModel):
    status: str
