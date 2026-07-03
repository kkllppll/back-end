from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.company import CompanyRepository
from app.repositories.company_invitation import CompanyInvitationRepository
from app.repositories.company_member import CompanyMemberRepository
from app.repositories.membership_request import MembershipRequestRepository



class UnitOfWork:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.companies = CompanyRepository(db)
        self.invitations = CompanyInvitationRepository(db)
        self.members = CompanyMemberRepository(db)
        self.requests = MembershipRequestRepository(db)

    async def __aenter__(self) -> "UnitOfWork":
        return self


    async def __aexit__(self, exc_type, exc, tb) -> None:
        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()

    async def commit(self) -> None:
        await self.db.commit()

    async def rollback(self) -> None:
        await self.db.rollback()

    async def refresh(self, obj) -> None:
        await self.db.refresh(obj)