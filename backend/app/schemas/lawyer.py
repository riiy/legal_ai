from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.case import CaseResponse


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
    name: str | None = None  # type: ignore[assignment]
    law_firm: str | None = Field(None, alias="lawFirm")  # type: ignore[assignment]
    license_number: str | None = Field(None, alias="licenseNumber")  # type: ignore[assignment]
    phone: str | None = None  # type: ignore[assignment]
    specialties: list[str] | None = None  # type: ignore[assignment]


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


class LawyerListResponse(BaseModel):
    lawyers: list[LawyerResponse]
    total: int
    page: int
    page_size: int


class LawyerVerifyRequest(BaseModel):
    verified: bool


class RecommendRequest(BaseModel):
    legal_field: str = Field(..., description="The primary legal field of the case")
    location: str | None = Field(None, description="Preferred location (extracted from case)")
    user_location: str | None = Field(None, description="User's location from IP geolocation")
    case_id: str | None = Field(None, description="Contextual case ID")
    case_description: str | None = Field(None, description="Case description for semantic matching")
    limit: int = Field(5, ge=1, le=20, description="Number of recommendations to return")


class RecommendationExplanation(BaseModel):
    """Per-dimension scoring breakdown for a recommendation."""

    dimension: str = Field(..., description="Scoring dimension (e.g. specialty, location)")
    score: float = Field(..., description="Raw score 0.0-1.0")
    weight: float = Field(..., description="Configured weight for this dimension")
    weighted_score: float = Field(..., description="score * weight")
    reason: str = Field("", description="Human-readable explanation in Chinese")


class RecommendedLawyerResponse(LawyerResponse):
    """Extended lawyer response with recommendation explainability."""

    match_score: int = Field(0, description="Overall match score 0-100")
    explanations: list[RecommendationExplanation] = Field(
        default_factory=list, description="Per-dimension scoring breakdown"
    )
    match_highlights: list[str] = Field(default_factory=list, description="Top reasons for this recommendation")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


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
