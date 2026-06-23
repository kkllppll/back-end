import uuid
from datetime import datetime
from pydantic import BaseModel, Field



class CompanyCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)


class CompanyDetailResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    is_visible: bool
    owner_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}



class CompanyUpdateRequest(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)


class CompanyVisibilityRequest(BaseModel):
    is_visible: bool


class CompaniesListResponse(BaseModel):
    items: list[CompanyDetailResponse]
    total: int
    skip: int
    limit: int