import uuid
from fastapi import HTTPException, status
from app.models.user import User
from app.models.company import Company
from app.models.company_invitation import CompanyInvitation
from app.models.enums import InvitationStatus
from app.repositories.company import CompanyRepository
from app.repositories.company_invitation import CompanyInvitationRepository
from app.repositories.company_member import CompanyMemberRepository
from app.core.unit_of_work import UnitOfWork




class CompanyInvitationService:
    def __init__(
        self,
        company_repository: CompanyRepository,
        invitation_repository: CompanyInvitationRepository,
        member_repository: CompanyMemberRepository,
        uow: UnitOfWork,
    ):
        self.company_repository = company_repository
        self.invitation_repository = invitation_repository
        self.member_repository = member_repository
        self.uow = uow




    async def _get_company_or_404(self, company_id: uuid.UUID) -> Company:
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        return company

    def _check_owner(self, company: Company, current_user: User) -> None:
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    async def _get_invitation_or_404(self, invitation_id: uuid.UUID) -> CompanyInvitation:
        invitation = await self.invitation_repository.get_invitation_by_id(invitation_id)
        if not invitation:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitation not found")
        return invitation

    def _check_invitee(self, invitation: CompanyInvitation, current_user: User) -> None:
        if invitation.invitee_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    def _check_pending(self, invitation: CompanyInvitation, action: str) -> None:
        if invitation.status != InvitationStatus.pending:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only pending invitations can be {action}",
            )





    async def send_invitation(self, company_id: uuid.UUID, invitee_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        self._check_owner(company, current_user)

        if invitee_id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot invite yourself")
        if await self.member_repository.get_member(company_id, invitee_id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is already a member")
        if await self.invitation_repository.get_pending_invitation(company_id, invitee_id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Invitation already sent")

        invitation = await self.invitation_repository.create_invitation(company_id, invitee_id)
        await self.uow.commit()
        await self.uow.refresh(invitation)
        return invitation





    async def cancel_invitation(self, invitation_id: uuid.UUID, current_user: User):
        invitation = await self._get_invitation_or_404(invitation_id)
        company = await self._get_company_or_404(invitation.company_id)
        self._check_owner(company, current_user)
        self._check_pending(invitation, action="cancelled")

        await self.invitation_repository.update_invitation_status(invitation, InvitationStatus.cancelled)
        await self.uow.commit()




    async def accept_invitation(self, invitation_id: uuid.UUID, current_user: User):
        invitation = await self._get_invitation_or_404(invitation_id)
        self._check_invitee(invitation, current_user)
        self._check_pending(invitation, action="accepted")

        try:
            await self.invitation_repository.update_invitation_status(invitation, InvitationStatus.accepted)
            await self.member_repository.create_member(invitation.company_id, current_user.id)
            await self.uow.commit()
            await self.uow.refresh(invitation)
        except Exception:
            await self.uow.rollback()
            raise
        return invitation




    async def decline_invitation(self, invitation_id: uuid.UUID, current_user: User):
        invitation = await self._get_invitation_or_404(invitation_id)
        self._check_invitee(invitation, current_user)
        self._check_pending(invitation, action="declined")

        updated = await self.invitation_repository.update_invitation_status(invitation, InvitationStatus.declined)
        await self.uow.commit()
        return updated



    async def get_company_invitations(self, company_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        self._check_owner(company, current_user)
        return await self.invitation_repository.get_invitations_by_company(company_id)

    async def get_my_invitations(self, current_user: User):
        return await self.invitation_repository.get_invitations_by_invitee(current_user.id)