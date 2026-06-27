import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.unit_of_work import UnitOfWork
from app.models.user import User
from app.services.auth import get_current_user
from app.repositories.company import CompanyRepository
from app.repositories.company_invitation import CompanyInvitationRepository
from app.repositories.company_member import CompanyMemberRepository
from app.services.company_invitation import CompanyInvitationService
from app.schemas.company_invitation import InvitationCreateRequest, InvitationResponse, InvitationsListResponse




router = APIRouter(tags=["invitations"])


def get_uow(db: AsyncSession = Depends(get_db)) -> UnitOfWork:
    return UnitOfWork(db)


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




@router.post("/companies/{company_id}/invitations", response_model=InvitationResponse, status_code=status.HTTP_201_CREATED)
async def send_invitation(
    company_id: uuid.UUID,
    body: InvitationCreateRequest,
    service: CompanyInvitationService = Depends(get_company_invitation_service),
    current_user: User = Depends(get_current_user),
):
    return await service.send_invitation(company_id=company_id, invitee_id=body.invitee_id, current_user=current_user)


@router.delete("/invitations/{invitation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_invitation(
    invitation_id: uuid.UUID,
    service: CompanyInvitationService = Depends(get_company_invitation_service),
    current_user: User = Depends(get_current_user),
):
    await service.cancel_invitation(invitation_id=invitation_id, current_user=current_user)



@router.post("/invitations/{invitation_id}/accept", response_model=InvitationResponse)
async def accept_invitation(
    invitation_id: uuid.UUID,
    service: CompanyInvitationService = Depends(get_company_invitation_service),
    current_user: User = Depends(get_current_user),
):
    return await service.accept_invitation(invitation_id=invitation_id, current_user=current_user)


@router.post("/invitations/{invitation_id}/decline", response_model=InvitationResponse)
async def decline_invitation(
    invitation_id: uuid.UUID,
    service: CompanyInvitationService = Depends(get_company_invitation_service),
    current_user: User = Depends(get_current_user),
):
    return await service.decline_invitation(invitation_id=invitation_id, current_user=current_user)



@router.get("/invitations/my", response_model=InvitationsListResponse)
async def get_my_invitations(
    service: CompanyInvitationService = Depends(get_company_invitation_service),
    current_user: User = Depends(get_current_user),
):
    invitations, total = await service.get_my_invitations(current_user=current_user)
    return InvitationsListResponse(items=invitations, total=total)



@router.get("/companies/{company_id}/invitations", response_model=InvitationsListResponse)
async def get_company_invitations(
    company_id: uuid.UUID,
    service: CompanyInvitationService = Depends(get_company_invitation_service),
    current_user: User = Depends(get_current_user),
):
    invitations, total = await service.get_company_invitations(company_id=company_id, current_user=current_user)
    return InvitationsListResponse(items=invitations, total=total)