from __future__ import annotations
from typing import TYPE_CHECKING
import uuid
from datetime import datetime
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
from app.models.enums import CompanyRole



if TYPE_CHECKING:
    from app.models.user import User
    from app.models.company import Company


class CompanyMember(Base):
    __tablename__ = "company_members"

    company_id: Mapped[uuid.UUID] = mapped_column(
        sa.ForeignKey("companies.id", ondelete="CASCADE"),
        primary_key=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    joined_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        nullable=False,
    )


    role: Mapped[CompanyRole] = mapped_column(
        sa.Enum(CompanyRole, name="company_role"),
        nullable=False, 
        default=CompanyRole.member,
        server_default=CompanyRole.member.value,
    )

    company: Mapped[Company] = relationship("Company", back_populates="members")
    user: Mapped[User] = relationship("User", back_populates="company_memberships")