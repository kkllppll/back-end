import uuid
from fastapi import HTTPException, status
from app.models.user import User
from app.repositories.company import CompanyRepository
from app.repositories.company_member import CompanyMemberRepository
from app.core.unit_of_work import UnitOfWork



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