import uuid
from fastapi import HTTPException, status
from app.models.user import User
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



    async def send_invitation(self, company_id: uuid.UUID, invitee_id: uuid.UUID, current_user: User):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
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
        invitation = await self.invitation_repository.get_invitation_by_id(invitation_id)
        if not invitation:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitation not found")
        company = await self.company_repository.get_company_by_id(invitation.company_id)
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        if invitation.status != InvitationStatus.pending:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending invitations can be cancelled")
        await self.invitation_repository.update_invitation_status(invitation, InvitationStatus.cancelled)
        await self.uow.commit()



    async def accept_invitation(self, invitation_id: uuid.UUID, current_user: User):
        invitation = await self.invitation_repository.get_invitation_by_id(invitation_id)
        if not invitation:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitation not found")
        if invitation.invitee_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        if invitation.status != InvitationStatus.pending:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending invitations can be accepted")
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
        invitation = await self.invitation_repository.get_invitation_by_id(invitation_id)
        if not invitation:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invitation not found")
        if invitation.invitee_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        if invitation.status != InvitationStatus.pending:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending invitations can be declined")
        updated = await self.invitation_repository.update_invitation_status(invitation, InvitationStatus.declined)
        await self.uow.commit()
        return updated  
    


    async def get_company_invitations(self, company_id: uuid.UUID, current_user: User):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        return await self.invitation_repository.get_invitations_by_company(company_id)

    async def get_my_invitations(self, current_user: User):
        return await self.invitation_repository.get_invitations_by_invitee(current_user.id)