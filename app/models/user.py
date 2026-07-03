from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base, TimestampMixin, UUIDMixin


class User(TimestampMixin, Base, UUIDMixin):

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    companies: Mapped[list["Company"]] = relationship("Company", back_populates="owner")



    received_invitations: Mapped[list["CompanyInvitation"]] = relationship(
        "CompanyInvitation", back_populates="invitee"
    )
    membership_requests: Mapped[list["MembershipRequest"]] = relationship(
        "MembershipRequest", back_populates="requester"
    )
    company_memberships: Mapped[list["CompanyMember"]] = relationship(
        "CompanyMember", back_populates="user"
    )


    def __repr__(self):
        return f"<User id={self.id} email={self.email} username={self.username}>"
    
