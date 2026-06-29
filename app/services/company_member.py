import uuid
from fastapi import HTTPException, status
from app.models.user import User
from app.repositories.company import CompanyRepository
from app.repositories.company_member import CompanyMemberRepository
from app.core.unit_of_work import UnitOfWork
from app.models.enums import CompanyRole



class CompanyMemberService:
    def __init__(
        self,
        company_repository: CompanyRepository,
        member_repository: CompanyMemberRepository,
        uow: UnitOfWork,
    ):
        self.company_repository = company_repository
        self.member_repository = member_repository
        self.uow = uow



    async def _get_company_or_404(self, company_id: uuid.UUID):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        return company
    

    def _check_owner(self, company, current_user: User):
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can manage admins")


    async def remove_member(self, company_id: uuid.UUID, user_id: uuid.UUID, current_user: User):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        if user_id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Owner cannot remove themselves")
        member = await self.member_repository.get_member(company_id, user_id)
        if not member:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
        await self.member_repository.delete_member(company_id, user_id)
        await self.uow.commit()



    async def leave_company(self, company_id: uuid.UUID, current_user: User):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        if company.owner_id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Owner cannot leave own company")
        member = await self.member_repository.get_member(company_id, current_user.id)
        if not member:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="You are not a member of this company")
        await self.member_repository.delete_member(company_id, current_user.id)
        await self.uow.commit()



    async def get_company_members(self, company_id: uuid.UUID, skip: int, limit: int):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        return await self.member_repository.get_members_by_company(company_id, skip, limit)
    

    async def appoint_admin(
        self, company_id: uuid.UUID, user_id: uuid.UUID, current_user: User
    ):
        company = await self._get_company_or_404(company_id)
        self._check_owner(company, current_user)

        member = await self.member_repository.get_member(company_id, user_id)
        if not member:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
        if member.role == CompanyRole.admin:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is already an admin")

        member.role = CompanyRole.admin
        await self.uow.commit()
        await self.uow.refresh(member)
        return member
    


    async def remove_admin(
        self, company_id: uuid.UUID, user_id: uuid.UUID, current_user: User
    ):
        company = await self._get_company_or_404(company_id)
        self._check_owner(company, current_user)

        member = await self.member_repository.get_member(company_id, user_id)
        if not member:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
        if member.role != CompanyRole.admin:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is not an admin")

        member.role = CompanyRole.member
        await self.uow.commit()

    async def get_admins(self, company_id: uuid.UUID, skip: int, limit: int):
        await self._get_company_or_404(company_id)
        return await self.member_repository.get_admins(company_id, skip, limit)