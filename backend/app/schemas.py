from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# User Schemas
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


# Verification Schemas
class VerificationRequest(BaseModel):
    email: EmailStr
    role: str  # "user" or "lawyer"
    captcha_token: str | None = Field(None, alias="captchaToken")


class VerificationVerify(BaseModel):
    email: EmailStr
    role: str  # "user" or "lawyer"
    code: str


# Lawyer Schemas
class RecommendRequest(BaseModel):
    legal_field: str = Field(..., description="The primary legal field of the case")
    location: str | None = Field(None, description="Preferred location (extracted from case)")
    user_location: str | None = Field(None, description="User's location from IP geolocation")
    case_id: str | None = Field(None, description="Contextual case ID")
    case_description: str | None = Field(None, description="Case description for semantic matching")
    limit: int = Field(5, ge=1, le=20, description="Number of recommendations to return")


class LawyerBase(BaseModel):
    email: EmailStr
    name: str
    law_firm: str = Field(alias="lawFirm")
    license_number: str = Field(alias="licenseNumber")
    phone: str
    specialties: list[str]
    experience: int | None = 0
    win_rate: float | None = 0.0
    location: str | None = None
    introduction: str | None = None
    tags: list[str] | None = []


class LawyerCreate(LawyerBase):
    password: str
    name: str | None = None
    law_firm: str | None = Field(None, alias="lawFirm")
    license_number: str | None = Field(None, alias="licenseNumber")
    phone: str | None = None
    specialties: list[str] | None = None


class LawyerLogin(BaseModel):
    email: EmailStr
    password: str


class LawyerUpdate(BaseModel):
    name: str | None = None
    law_firm: str | None = Field(None, alias="lawFirm")
    license_number: str | None = Field(None, alias="licenseNumber")
    phone: str | None = None
    specialties: list[str] | None = None
    experience: int | None = None
    win_rate: float | None = None
    location: str | None = None
    introduction: str | None = None
    tags: list[str] | None = None


class LawyerResponse(LawyerBase):
    id: str
    verified: bool
    is_email_verified: bool = Field(alias="isEmailVerified")
    rating: float
    review_count: int
    case_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


# Chat Schemas
class ChatRequest(BaseModel):
    message: str


# Case Schemas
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


# Auth Response
class Token(BaseModel):
    access_token: str
    token_type: str


class AuthResponse(BaseModel):
    user: UserResponse | None = None
    lawyer: LawyerResponse | None = None
    session: Token


# Admin Schemas
class AdminLogin(BaseModel):
    email: EmailStr
    password: str


class AdminResponse(BaseModel):
    id: str
    email: EmailStr
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminAuthResponse(BaseModel):
    admin: AdminResponse
    session: Token


# Admin Lawyer Management Schemas
class LawyerListResponse(BaseModel):
    lawyers: list[LawyerResponse]
    total: int
    page: int
    page_size: int


class LawyerVerifyRequest(BaseModel):
    verified: bool


class LawyerLeadResponse(BaseModel):
    id: str
    case_id: str = Field(alias="case_id")
    lawyer_id: str = Field(alias="lawyer_id")
    user_id: str = Field(alias="user_id")
    status: str
    created_at: datetime
    updated_at: datetime
    case: CaseResponse | None = None

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


# Lawyer Classic Case Schemas
class LawyerClassicCaseBase(BaseModel):
    title: str
    summary: str
    case_type: str = Field(alias="caseType")
    client_demand: str = Field(alias="clientDemand")
    final_result: str = Field(alias="finalResult")

    model_config = ConfigDict(populate_by_name=True)


class LawyerClassicCaseCreate(LawyerClassicCaseBase):
    pass


class LawyerClassicCaseUpdate(BaseModel):
    title: str | None = None
    summary: str | None = None
    case_type: str | None = Field(None, alias="caseType")
    client_demand: str | None = Field(None, alias="clientDemand")
    final_result: str | None = Field(None, alias="finalResult")

    model_config = ConfigDict(populate_by_name=True)


class LawyerClassicCaseResponse(LawyerClassicCaseBase):
    id: str
    lawyer_id: str = Field(alias="lawyerId")
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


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


# Admin User Management Schemas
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


# Admin Case Management Schemas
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


# Similar Case Search Schemas
class SimilarCaseSearchRequest(BaseModel):
    """Request schema for searching similar cases."""

    query: str = Field(..., min_length=10, description="Case description or search query")
    case_type: str | None = Field(None, alias="caseType", description="Filter by case type")
    limit: int = Field(5, ge=1, le=20, description="Number of results to return")

    model_config = ConfigDict(populate_by_name=True)


class LegalProvision(BaseModel):
    """Referenced law article."""

    tkx: str | None = None  # Article number
    fgid: str | None = None  # Law ID
    fgmc: str | None = None  # Law name

    model_config = ConfigDict(from_attributes=True)


class SimilarCaseSummary(BaseModel):
    """Summary of a similar case (for list view)."""

    id: str
    case_number: str = Field(alias="caseNumber")
    title: str
    court_name: str | None = Field(None, alias="courtName")
    case_type: str | None = Field(None, alias="caseType")
    procedure_stage: str | None = Field(None, alias="procedureStage")
    judgment_date: str | None = Field(None, alias="judgmentDate")
    case_categories: list[str] = Field(default_factory=list, alias="caseCategories")
    keywords: list[str] = Field(default_factory=list)
    similarity_score: float = Field(alias="similarityScore")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class SimilarCaseDetail(SimilarCaseSummary):
    """Detailed view of a similar case (for expanded view)."""

    facts_summary: str | None = Field(None, alias="factsSummary")
    court_opinion: str | None = Field(None, alias="courtOpinion")
    judgment_result: str | None = Field(None, alias="judgmentResult")
    legal_provisions: list[LegalProvision] = Field(default_factory=list, alias="legalProvisions")
    semantic_score: float | None = Field(None, alias="semanticScore")
    keyword_score: float | None = Field(None, alias="keywordScore")


class SimilarCaseSearchResponse(BaseModel):
    """Response schema for similar case search."""

    cases: list[SimilarCaseDetail]
    total: int
    query: str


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

    model_config = ConfigDict(from_attributes=True)


class FeedbackStatusUpdate(BaseModel):
    """Schema for updating feedback status."""

    status: str = Field(..., pattern="^(new|read|archived)$", description="New status (new, read, archived)")
