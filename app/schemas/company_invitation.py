import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.enums import InvitationStatus




class InvitationCreateRequest(BaseModel):
    invitee_id: uuid.UUID


class InvitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    invitee_id: uuid.UUID
    status: InvitationStatus
    created_at: datetime
    updated_at: datetime



class InvitationsListResponse(BaseModel):
    items: list[InvitationResponse]
    total: int