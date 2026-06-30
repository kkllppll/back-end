from datetime import datetime, timezone
from sqlalchemy import String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import Base
import uuid


class Company(Base):

    __tablename__ = "companies"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),)

    owner: Mapped["User"] = relationship("User", back_populates="companies")
    quizzes: Mapped[list["Quiz"]] = relationship(back_populates="company")



    invitations: Mapped[list["CompanyInvitation"]] = relationship(
        "CompanyInvitation", back_populates="company"
    )
    membership_requests: Mapped[list["MembershipRequest"]] = relationship(
        "MembershipRequest", back_populates="company"
    )
    members: Mapped[list["CompanyMember"]] = relationship(
        "CompanyMember", back_populates="company"
    )