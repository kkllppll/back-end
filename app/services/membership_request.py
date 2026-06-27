import uuid
from fastapi import HTTPException, status
from app.models.user import User
from app.models.enums import MembershipRequestStatus
from app.repositories.company import CompanyRepository
from app.repositories.membership_request import MembershipRequestRepository
from app.repositories.company_member import CompanyMemberRepository
from app.core.unit_of_work import UnitOfWork


class MembershipRequestService:
    def __init__(
        self,
        company_repository: CompanyRepository,
        request_repository: MembershipRequestRepository,
        member_repository: CompanyMemberRepository,
        uow: UnitOfWork,
    ):
        self.company_repository = company_repository
        self.request_repository = request_repository
        self.member_repository = member_repository
        self.uow = uow




    async def send_membership_request(self, company_id: uuid.UUID, current_user: User):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        if company.owner_id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Owner cannot request to join own company")
        if await self.member_repository.get_member(company_id, current_user.id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already a member")
        if await self.request_repository.get_pending_membership_request(company_id, current_user.id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request already sent")
        request = await self.request_repository.create_membership_request(company_id, current_user.id)
        await self.uow.commit()
        await self.uow.refresh(request)
        return request
    


    async def cancel_membership_request(self, request_id: uuid.UUID, current_user: User):
        request = await self.request_repository.get_membership_request_by_id(request_id)
        if not request:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
        if request.requester_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        if request.status != MembershipRequestStatus.pending:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending requests can be cancelled")
        await self.request_repository.update_membership_request_status(request, MembershipRequestStatus.cancelled)
        await self.uow.commit()



    async def accept_membership_request(self, request_id: uuid.UUID, current_user: User):
        request = await self.request_repository.get_membership_request_by_id(request_id)
        if not request:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
        company = await self.company_repository.get_company_by_id(request.company_id)
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        if request.status != MembershipRequestStatus.pending:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending requests can be accepted")
        try:
            await self.request_repository.update_membership_request_status(request, MembershipRequestStatus.accepted)
            await self.member_repository.create_member(request.company_id, request.requester_id)
            await self.uow.commit()
            await self.uow.refresh(request)
        except Exception:
            await self.uow.rollback()
            raise
        return request
    


    async def decline_membership_request(self, request_id: uuid.UUID, current_user: User):
        request = await self.request_repository.get_membership_request_by_id(request_id)
        if not request:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
        company = await self.company_repository.get_company_by_id(request.company_id)
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        if request.status != MembershipRequestStatus.pending:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only pending requests can be declined")
        updated = await self.request_repository.update_membership_request_status(request, MembershipRequestStatus.declined)
        await self.uow.commit()
        return updated 
    


    async def get_company_requests(self, company_id: uuid.UUID, current_user: User):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        return await self.request_repository.get_pending_requests_by_company(company_id)

    async def get_my_requests(self, current_user: User):
        return await self.request_repository.get_requests_by_requester(current_user.id)