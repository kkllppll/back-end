import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.enums import CompanyRole



class CompanyMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    company_id: uuid.UUID
    user_id: uuid.UUID
    joined_at: datetime
    role: CompanyRole


class CompanyMembersListResponse(BaseModel):
    items: list[CompanyMemberResponse]
    total: int
    skip: int
    limit: int