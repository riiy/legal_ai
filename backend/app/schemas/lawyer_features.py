from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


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
