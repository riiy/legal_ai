from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str


class VerificationRequest(BaseModel):
    email: EmailStr
    role: str  # "user" or "lawyer"
    captcha_token: str | None = Field(None, alias="captchaToken")


class VerificationVerify(BaseModel):
    email: EmailStr
    role: str  # "user" or "lawyer"
    code: str


class AdminLogin(BaseModel):
    email: EmailStr
    password: str
