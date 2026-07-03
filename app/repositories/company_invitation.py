import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.company_invitation import CompanyInvitation
from app.models.enums import InvitationStatus


class CompanyInvitationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db




    async def create_invitation(self, company_id: uuid.UUID, invitee_id: uuid.UUID) -> CompanyInvitation:
        invitation = CompanyInvitation(company_id=company_id, invitee_id=invitee_id)
        self.db.add(invitation)
        return invitation
    

    async def get_invitation_by_id(self, invitation_id: uuid.UUID) -> CompanyInvitation | None:
        result = await self.db.execute(
            select(CompanyInvitation).where(CompanyInvitation.id == invitation_id)
        )
        return result.scalar_one_or_none()
    

    async def get_pending_invitation(self, company_id: uuid.UUID, invitee_id: uuid.UUID) -> CompanyInvitation | None:
        result = await self.db.execute(
            select(CompanyInvitation).where(
                CompanyInvitation.company_id == company_id,
                CompanyInvitation.invitee_id == invitee_id,
                CompanyInvitation.status == InvitationStatus.pending,
            )
        )
        return result.scalar_one_or_none()
    


    async def update_invitation_status(self, invitation: CompanyInvitation, status: InvitationStatus) -> CompanyInvitation:
        invitation.status = status
        return invitation


    async def get_invitations_by_company(self, company_id: uuid.UUID) -> tuple[list[CompanyInvitation], int]:
        total_result = await self.db.execute(
            select(func.count()).select_from(CompanyInvitation).where(
                CompanyInvitation.company_id == company_id
            )
        )
        total = total_result.scalar_one()
        result = await self.db.execute(
            select(CompanyInvitation).where(CompanyInvitation.company_id == company_id)
        )
        return list(result.scalars().all()), total
    

    async def get_invitations_by_invitee(self, invitee_id: uuid.UUID) -> tuple[list[CompanyInvitation], int]:
        total_result = await self.db.execute(
            select(func.count()).select_from(CompanyInvitation).where(
                CompanyInvitation.invitee_id == invitee_id
            )
        )
        total = total_result.scalar_one()
        result = await self.db.execute(
            select(CompanyInvitation).where(CompanyInvitation.invitee_id == invitee_id)
        )
        return list(result.scalars().all()), total