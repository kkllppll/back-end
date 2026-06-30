from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.unit_of_work import UnitOfWork
from app.repositories.company import CompanyRepository
from app.repositories.company_member import CompanyMemberRepository
from app.repositories.company_invitation import CompanyInvitationRepository
from app.repositories.membership_request import MembershipRequestRepository
from app.services.company_member import CompanyMemberService
from app.services.company_invitation import CompanyInvitationService
from app.services.membership_request import MembershipRequestService




def get_uow(db: AsyncSession = Depends(get_db)) -> UnitOfWork:
    return UnitOfWork(db)



def get_company_member_service(
    db: AsyncSession = Depends(get_db),
    uow: UnitOfWork = Depends(get_uow),
) -> CompanyMemberService:
    return CompanyMemberService(
        company_repository=CompanyRepository(db),
        member_repository=CompanyMemberRepository(db),
        uow=uow,
    )


def get_company_invitation_service(
    db: AsyncSession = Depends(get_db),
    uow: UnitOfWork = Depends(get_uow),
) -> CompanyInvitationService:
    return CompanyInvitationService(
        company_repository=CompanyRepository(db),
        invitation_repository=CompanyInvitationRepository(db),
        member_repository=CompanyMemberRepository(db),
        uow=uow,
    )


def get_membership_request_service(
    db: AsyncSession = Depends(get_db),
    uow: UnitOfWork = Depends(get_uow),
) -> MembershipRequestService:
    return MembershipRequestService(
        company_repository=CompanyRepository(db),
        request_repository=MembershipRequestRepository(db),
        member_repository=CompanyMemberRepository(db),
        uow=uow,
    )

