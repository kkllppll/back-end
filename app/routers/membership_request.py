import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.unit_of_work import UnitOfWork
from app.models.user import User
from app.services.auth import get_current_user
from app.repositories.company import CompanyRepository
from app.repositories.membership_request import MembershipRequestRepository
from app.repositories.company_member import CompanyMemberRepository
from app.services.membership_request import MembershipRequestService
from app.schemas.membership_request import MembershipRequestResponse, MembershipRequestsListResponse




router = APIRouter(tags=["membership-requests"])


def get_uow(db: AsyncSession = Depends(get_db)) -> UnitOfWork:
    return UnitOfWork(db)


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



@router.post("/companies/{company_id}/requests", response_model=MembershipRequestResponse, status_code=status.HTTP_201_CREATED)
async def send_membership_request(
    company_id: uuid.UUID,
    service: MembershipRequestService = Depends(get_membership_request_service),
    current_user: User = Depends(get_current_user),
):
    return await service.send_membership_request(company_id=company_id, current_user=current_user)



@router.delete("/requests/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_membership_request(
    request_id: uuid.UUID,
    service: MembershipRequestService = Depends(get_membership_request_service),
    current_user: User = Depends(get_current_user),
):
    await service.cancel_membership_request(request_id=request_id, current_user=current_user)



@router.post("/requests/{request_id}/accept", response_model=MembershipRequestResponse)
async def accept_membership_request(
    request_id: uuid.UUID,
    service: MembershipRequestService = Depends(get_membership_request_service),
    current_user: User = Depends(get_current_user),
):
    return await service.accept_membership_request(request_id=request_id, current_user=current_user)



@router.post("/requests/{request_id}/decline", response_model=MembershipRequestResponse)
async def decline_membership_request(
    request_id: uuid.UUID,
    service: MembershipRequestService = Depends(get_membership_request_service),
    current_user: User = Depends(get_current_user),
):
    return await service.decline_membership_request(request_id=request_id, current_user=current_user)



@router.get("/requests/my", response_model=MembershipRequestsListResponse)
async def get_my_requests(
    service: MembershipRequestService = Depends(get_membership_request_service),
    current_user: User = Depends(get_current_user),
):
    requests, total = await service.get_my_requests(current_user=current_user)
    return MembershipRequestsListResponse(items=requests, total=total)



@router.get("/companies/{company_id}/requests", response_model=MembershipRequestsListResponse)
async def get_company_requests(
    company_id: uuid.UUID,
    service: MembershipRequestService = Depends(get_membership_request_service),
    current_user: User = Depends(get_current_user),
):
    requests, total = await service.get_company_requests(company_id=company_id, current_user=current_user)
    return MembershipRequestsListResponse(items=requests, total=total)