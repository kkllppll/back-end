import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict



class CompanyMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    company_id: uuid.UUID
    user_id: uuid.UUID
    joined_at: datetime


class CompanyMembersListResponse(BaseModel):
    items: list[CompanyMemberResponse]
    total: int
    skip: int
    limit: int