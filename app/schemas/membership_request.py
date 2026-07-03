import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.enums import InvitationStatus



class MembershipRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    requester_id: uuid.UUID
    status: InvitationStatus
    created_at: datetime
    updated_at: datetime



class MembershipRequestsListResponse(BaseModel):
    items: list[MembershipRequestResponse]
    total: int