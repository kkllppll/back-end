import uuid
from fastapi import HTTPException, status
from app.models.company import Company
from app.models.company_member import CompanyMember
from app.models.user import User
from app.models.enums import CompanyRole
from app.core.unit_of_work import UnitOfWork


class CompanyMemberService:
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
        


    async def _get_member_or_404(self, company_id: uuid.UUID, user_id: uuid.UUID) -> CompanyMember:
        member = await self.uow.members.get_member(company_id, user_id)
        if not member:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
        return member
    



    async def remove_member(self, company_id: uuid.UUID, user_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        self._check_owner(company, current_user)
        if user_id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Owner cannot remove themselves")
        await self._get_member_or_404(company_id, user_id)

        async with self.uow:
            await self.uow.members.delete_member(company_id, user_id)




    async def leave_company(self, company_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        if company.owner_id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Owner cannot leave own company")

        member = await self.uow.members.get_member(company_id, current_user.id)
        if not member:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="You are not a member of this company")

        async with self.uow:
            await self.uow.members.delete_member(company_id, current_user.id)



    async def get_company_members(self, company_id: uuid.UUID, skip: int, limit: int):
        await self._get_company_or_404(company_id)
        return await self.uow.members.get_members_by_company(company_id, skip, limit)
    


    async def appoint_admin(self, company_id: uuid.UUID, user_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        self._check_owner(company, current_user)
        member = await self._get_member_or_404(company_id, user_id)
        if member.role == CompanyRole.admin:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is already an admin")

        async with self.uow:
            member.role = CompanyRole.admin
        await self.uow.refresh(member)
        return member




    async def remove_admin(self, company_id: uuid.UUID, user_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        self._check_owner(company, current_user)
        member = await self._get_member_or_404(company_id, user_id)
        if member.role != CompanyRole.admin:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is not an admin")

        async with self.uow:
            member.role = CompanyRole.member
        await self.uow.refresh(member)
        return member

    async def get_admins(self, company_id: uuid.UUID, skip: int, limit: int):
        await self._get_company_or_404(company_id)
        return await self.uow.members.get_admins(company_id, skip, limit)