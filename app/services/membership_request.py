import uuid
from fastapi import HTTPException, status
from app.models.company import Company
from app.models.membership_request import MembershipRequest
from app.models.user import User
from app.models.enums import InvitationStatus
from app.core.unit_of_work import UnitOfWork


class MembershipRequestService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow


        

    async def _get_company_or_404(self, company_id: uuid.UUID) -> Company:
        company = await self.uow.companies.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        return company

    def _check_owner(self, company: Company, current_user: User) -> None:
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        


    async def _get_request_or_404(self, request_id: uuid.UUID) -> MembershipRequest:
        request = await self.uow.requests.get_membership_request_by_id(request_id)
        if not request:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
        return request



    def _check_requester(self, request: MembershipRequest, current_user: User) -> None:
        if request.requester_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")



    def _check_pending(self, request: MembershipRequest, action: str) -> None:
        if request.status != InvitationStatus.pending:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only pending requests can be {action}",
            )



    async def send_membership_request(self, company_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        if company.owner_id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Owner cannot request to join own company")
        if await self.uow.members.get_member(company_id, current_user.id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already a member")
        if await self.uow.requests.get_pending_membership_request(company_id, current_user.id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request already sent")

        async with self.uow:
            request = await self.uow.requests.create_membership_request(company_id, current_user.id)
            await self.uow.refresh(request)
        return request
    



    async def cancel_membership_request(self, request_id: uuid.UUID, current_user: User):
        request = await self._get_request_or_404(request_id)
        self._check_requester(request, current_user)
        self._check_pending(request, action="cancelled")

        async with self.uow:
            await self.uow.requests.update_membership_request_status(request, InvitationStatus.cancelled)




    async def accept_membership_request(self, request_id: uuid.UUID, current_user: User):
        request = await self._get_request_or_404(request_id)
        company = await self._get_company_or_404(request.company_id)
        self._check_owner(company, current_user)
        self._check_pending(request, action="accepted")

        async with self.uow:
            await self.uow.requests.update_membership_request_status(request, InvitationStatus.accepted)
            await self.uow.members.create_member(request.company_id, request.requester_id)
            await self.uow.refresh(request)
        return request
    



    async def decline_membership_request(self, request_id: uuid.UUID, current_user: User):
        request = await self._get_request_or_404(request_id)
        company = await self._get_company_or_404(request.company_id)
        self._check_owner(company, current_user)
        self._check_pending(request, action="declined")

        async with self.uow:
            updated = await self.uow.requests.update_membership_request_status(request, InvitationStatus.declined)
        return updated




    async def get_company_requests(self, company_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        self._check_owner(company, current_user)
        return await self.uow.requests.get_pending_requests_by_company(company_id)

    async def get_my_requests(self, current_user: User):
        return await self.uow.requests.get_requests_by_requester(current_user.id)