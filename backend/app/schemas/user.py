from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    name: str
    password: str


class UserLogin(UserBase):
    password: str


class UserResponse(UserBase):
    id: str
    name: str
    is_email_verified: bool = Field(alias="isEmailVerified")
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
