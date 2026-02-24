from pydantic import BaseModel, ConfigDict, Field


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
