import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.membership_request import MembershipRequest
from app.models.enums import MembershipRequestStatus


class MembershipRequestRepository:
    def __init__(self, db: AsyncSession):
        self.db = db



    async def create_membership_request(self, company_id: uuid.UUID, requester_id: uuid.UUID) -> MembershipRequest:
        request = MembershipRequest(company_id=company_id, requester_id=requester_id)
        self.db.add(request)
        return request

    async def get_membership_request_by_id(self, request_id: uuid.UUID) -> MembershipRequest | None:
        result = await self.db.execute(
            select(MembershipRequest).where(MembershipRequest.id == request_id)
        )
        return result.scalar_one_or_none()
    

    async def get_pending_membership_request(self, company_id: uuid.UUID, requester_id: uuid.UUID) -> MembershipRequest | None:
        result = await self.db.execute(
            select(MembershipRequest).where(
                MembershipRequest.company_id == company_id,
                MembershipRequest.requester_id == requester_id,
                MembershipRequest.status == MembershipRequestStatus.pending,
            )
        )
        return result.scalar_one_or_none()

    async def update_membership_request_status(self, request: MembershipRequest, status: MembershipRequestStatus) -> MembershipRequest:
        request.status = status
        return request
    


    async def get_pending_requests_by_company(self, company_id: uuid.UUID) -> tuple[list[MembershipRequest], int]:
        total_result = await self.db.execute(
            select(func.count()).select_from(MembershipRequest).where(
                MembershipRequest.company_id == company_id,
                MembershipRequest.status == MembershipRequestStatus.pending
            )
        )
        total = total_result.scalar_one()
        result = await self.db.execute(
            select(MembershipRequest).where(
                MembershipRequest.company_id == company_id,
                MembershipRequest.status == MembershipRequestStatus.pending
            )
        )
        return list(result.scalars().all()), total
    

    
    

    async def get_requests_by_requester(self, requester_id: uuid.UUID) -> tuple[list[MembershipRequest], int]:
        total_result = await self.db.execute(
            select(func.count()).select_from(MembershipRequest).where(
                MembershipRequest.requester_id == requester_id
            )
        )
        total = total_result.scalar_one()
        result = await self.db.execute(
            select(MembershipRequest).where(MembershipRequest.requester_id == requester_id)
        )
        return list(result.scalars().all()), total