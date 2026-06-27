from __future__ import annotations
from typing import TYPE_CHECKING
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
from app.models.base import UUIDMixin, TimestampMixin
from app.models.enums import InvitationStatus
import uuid



if TYPE_CHECKING:
    from app.models.user import User
    from app.models.company import Company



class CompanyInvitation(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "company_invitations"

    company_id: Mapped[uuid.UUID] = mapped_column(
        sa.ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
    )
    invitee_id: Mapped[uuid.UUID] = mapped_column(
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    status: Mapped[InvitationStatus] = mapped_column(
        sa.Enum(InvitationStatus, name="invitationstatus"),
        nullable=False,
        default=InvitationStatus.pending,
        server_default=InvitationStatus.pending.value,
    )

    company: Mapped[Company] = relationship("Company", back_populates="invitations")
    invitee: Mapped[User] = relationship("User", back_populates="received_invitations")