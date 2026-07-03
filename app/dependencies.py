from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.unit_of_work import UnitOfWork
from app.services.company_member import CompanyMemberService
from app.services.company_invitation import CompanyInvitationService
from app.services.membership_request import MembershipRequestService


def get_uow(db: AsyncSession = Depends(get_db)) -> UnitOfWork:
    return UnitOfWork(db)





def get_company_member_service(uow: UnitOfWork = Depends(get_uow)) -> CompanyMemberService:
    return CompanyMemberService(uow=uow)


def get_company_invitation_service(uow: UnitOfWork = Depends(get_uow)) -> CompanyInvitationService:
    return CompanyInvitationService(uow=uow)


def get_membership_request_service(uow: UnitOfWork = Depends(get_uow)) -> MembershipRequestService:
    return MembershipRequestService(uow=uow)