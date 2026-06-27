import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.unit_of_work import UnitOfWork
from app.models.user import User
from app.services.auth import get_current_user
from app.repositories.company import CompanyRepository
from app.repositories.company_member import CompanyMemberRepository
from app.services.company_member import CompanyMemberService
from app.schemas.company_member import CompanyMembersListResponse
from app.schemas.pagination import PaginationParams




router = APIRouter(tags=["members"])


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




@router.delete("/companies/{company_id}/members/me", status_code=status.HTTP_204_NO_CONTENT)
async def leave_company(
    company_id: uuid.UUID,
    service: CompanyMemberService = Depends(get_company_member_service),
    current_user: User = Depends(get_current_user),
):
    await service.leave_company(company_id=company_id, current_user=current_user)




@router.delete("/companies/{company_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(
    company_id: uuid.UUID,
    user_id: uuid.UUID,
    service: CompanyMemberService = Depends(get_company_member_service),
    current_user: User = Depends(get_current_user),
):
    await service.remove_member(company_id=company_id, user_id=user_id, current_user=current_user)




@router.get("/companies/{company_id}/members", response_model=CompanyMembersListResponse)
async def get_company_members(
    company_id: uuid.UUID,
    pagination: PaginationParams = Depends(),
    service: CompanyMemberService = Depends(get_company_member_service),
    current_user: User = Depends(get_current_user),
):
    members, total = await service.get_company_members(
        company_id=company_id, skip=pagination.skip, limit=pagination.limit
    )
    return CompanyMembersListResponse(items=members, total=total, skip=pagination.skip, limit=pagination.limit)