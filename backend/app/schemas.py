
from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict
from typing import List, Optional, Any
from datetime import datetime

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
    role: str # "user" or "lawyer"
    captcha_token: Optional[str] = Field(None, alias="captchaToken")

class VerificationVerify(BaseModel):
    email: EmailStr
    role: str # "user" or "lawyer"
    code: str

# Lawyer Schemas
class RecommendRequest(BaseModel):
    legal_field: str = Field(..., description="The primary legal field of the case")
    location: Optional[str] = Field(None, description="Preferred location (extracted from case)")
    user_location: Optional[str] = Field(None, description="User's location from IP geolocation")
    case_id: Optional[str] = Field(None, description="Contextual case ID")
    case_description: Optional[str] = Field(None, description="Case description for semantic matching")
    limit: int = Field(5, ge=1, le=20, description="Number of recommendations to return")

class LawyerBase(BaseModel):
    email: EmailStr
    name: str
    law_firm: str = Field(alias="lawFirm")
    license_number: str = Field(alias="licenseNumber")
    phone: str
    specialties: List[str]
    experience: Optional[int] = 0
    win_rate: Optional[float] = 0.0
    location: Optional[str] = None
    introduction: Optional[str] = None
    tags: Optional[List[str]] = []

class LawyerCreate(LawyerBase):
    password: str
    name: Optional[str] = None
    law_firm: Optional[str] = Field(None, alias="lawFirm")
    license_number: Optional[str] = Field(None, alias="licenseNumber")
    phone: Optional[str] = None
    specialties: Optional[List[str]] = None

class LawyerLogin(BaseModel):
    email: EmailStr
    password: str

class LawyerUpdate(BaseModel):
    name: Optional[str] = None
    law_firm: Optional[str] = Field(None, alias="lawFirm")
    license_number: Optional[str] = Field(None, alias="licenseNumber")
    phone: Optional[str] = None
    specialties: Optional[List[str]] = None
    experience: Optional[int] = None
    win_rate: Optional[float] = None
    location: Optional[str] = None
    introduction: Optional[str] = None
    tags: Optional[List[str]] = None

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
    title: Optional[str] = None
    summary: str
    analysis: str
    win_rate: str
    verdict_prediction: str
    detailed_verdict: Optional[str] = None
    next_steps: List[str]
    legal_field: str
    success_justification: List[str]

class CaseBase(BaseModel):
    conversation: List[dict] = []
    evidence: List[dict] = []
    evidence_checklist: List[dict] = []
    analysis: Optional[dict] = None
    win_rate: Optional[int] = None
    total_points_cost: Optional[int] = Field(0)
    status: str = "draft"

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    @field_validator('evidence_checklist', mode='before')
    @classmethod
    def set_evidence_checklist(cls, v: Any) -> List[dict]:
        return v or []

class CaseCreate(CaseBase):
    id: Optional[str] = None # Allow client to provide ID

class CaseResponse(CaseBase):
    id: str
    user_id: str
    created_at: datetime
    has_comments: bool = False
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CaseListResponse(BaseModel):
    cases: List[CaseResponse]

# Auth Response
class Token(BaseModel):
    access_token: str
    token_type: str

class AuthResponse(BaseModel):
    user: Optional[UserResponse] = None
    lawyer: Optional[LawyerResponse] = None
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
    lawyers: List[LawyerResponse]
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
    case: Optional[CaseResponse] = None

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
    title: Optional[str] = None
    summary: Optional[str] = None
    case_type: Optional[str] = Field(None, alias="caseType")
    client_demand: Optional[str] = Field(None, alias="clientDemand")
    final_result: Optional[str] = Field(None, alias="finalResult")
    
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
    updated_at: Optional[datetime] = None
    case_count: int = 0

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class AdminUserListResponse(BaseModel):
    users: List[AdminUserResponse]
    total: int
    page: int
    page_size: int


# Admin Case Management Schemas
class AdminCaseResponse(BaseModel):
    id: str
    user_id: str
    user_email: Optional[str] = None
    user_name: Optional[str] = None
    status: str
    win_rate: Optional[int] = None
    total_points_cost: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class AdminCaseListResponse(BaseModel):
    cases: List[AdminCaseResponse]
    total: int
    page: int
    page_size: int

class AdminCaseStatusUpdate(BaseModel):
    status: str


# Similar Case Search Schemas
class SimilarCaseSearchRequest(BaseModel):
    """Request schema for searching similar cases."""
    query: str = Field(..., min_length=10, description="Case description or search query")
    case_type: Optional[str] = Field(None, alias="caseType", description="Filter by case type")
    limit: int = Field(5, ge=1, le=20, description="Number of results to return")

    model_config = ConfigDict(populate_by_name=True)


class LegalProvision(BaseModel):
    """Referenced law article."""
    tkx: Optional[str] = None  # Article number
    fgid: Optional[str] = None  # Law ID
    fgmc: Optional[str] = None  # Law name

    model_config = ConfigDict(from_attributes=True)


class SimilarCaseSummary(BaseModel):
    """Summary of a similar case (for list view)."""
    id: str
    case_number: str = Field(alias="caseNumber")
    title: str
    court_name: Optional[str] = Field(None, alias="courtName")
    case_type: Optional[str] = Field(None, alias="caseType")
    procedure_stage: Optional[str] = Field(None, alias="procedureStage")
    judgment_date: Optional[str] = Field(None, alias="judgmentDate")
    case_categories: List[str] = Field(default_factory=list, alias="caseCategories")
    keywords: List[str] = Field(default_factory=list)
    similarity_score: float = Field(alias="similarityScore")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class SimilarCaseDetail(SimilarCaseSummary):
    """Detailed view of a similar case (for expanded view)."""
    facts_summary: Optional[str] = Field(None, alias="factsSummary")
    court_opinion: Optional[str] = Field(None, alias="courtOpinion")
    judgment_result: Optional[str] = Field(None, alias="judgmentResult")
    legal_provisions: List[LegalProvision] = Field(default_factory=list, alias="legalProvisions")
    semantic_score: Optional[float] = Field(None, alias="semanticScore")
    keyword_score: Optional[float] = Field(None, alias="keywordScore")


class SimilarCaseSearchResponse(BaseModel):
    """Response schema for similar case search."""
    cases: List[SimilarCaseDetail]
    total: int
    query: str


# Feedback Schemas
class FeedbackCreate(BaseModel):
    """Schema for creating feedback."""
    content: str = Field(..., min_length=10, max_length=2000, description="Feedback content")
    rating: Optional[int] = Field(None, ge=1, le=5, description="Optional rating 1-5")

class FeedbackResponse(BaseModel):
    """Schema for feedback response."""
    id: str
    user_id: Optional[str] = None
    lawyer_id: Optional[str] = None
    content: str
    rating: Optional[int] = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class FeedbackListResponse(BaseModel):
    """Schema for feedback list response."""
    items: List[FeedbackResponse]
    total: int
    page: int
    page_size: int

    model_config = ConfigDict(from_attributes=True)

class FeedbackStatusUpdate(BaseModel):
    """Schema for updating feedback status."""
    status: str = Field(..., pattern="^(new|read|archived)$", description="New status (new, read, archived)")

