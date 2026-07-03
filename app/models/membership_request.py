from __future__ import annotations
from typing import TYPE_CHECKING
import uuid
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
from app.models.base import UUIDMixin, TimestampMixin
from app.models.enums import InvitationStatus

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.company import Company


    

class MembershipRequest(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "membership_requests"

    company_id: Mapped[uuid.UUID] = mapped_column(
        sa.ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
    )
    requester_id: Mapped[uuid.UUID] = mapped_column(
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    status: Mapped[InvitationStatus] = mapped_column(
        sa.Enum(InvitationStatus, name="membershiprequeststatus"),
        nullable=False,
        default=InvitationStatus.pending,
        server_default=InvitationStatus.pending.value,
    )

    company: Mapped[Company] = relationship("Company", back_populates="membership_requests")
    requester: Mapped[User] = relationship("User", back_populates="membership_requests")