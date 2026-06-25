import uuid
from app.models.company import Company
from fastapi import HTTPException, status
from app.models.user import User
from app.repositories.company import CompanyRepository



class CompanyService:
    def __init__(self, company_repository: CompanyRepository):
        self.company_repository = company_repository

    async def create_company(self, name: str, description: str | None, owner_id: uuid.UUID):

        return await self.company_repository.create_company(name=name, description=description, owner_id=owner_id)





    async def get_company_or_404(self, company_id: uuid.UUID):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        return company


    def check_owner(self, company: Company, current_user: User):
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        

    async def update_company(self, company_id: uuid.UUID, name: str | None, description: str | None, current_user: User):
        company = await self.get_company_or_404(company_id)
        self.check_owner(company, current_user)
        return await self.company_repository.update_company(company, name, description)


    async def delete_company(self, company_id: uuid.UUID, current_user: User):
        company = await self.get_company_or_404(company_id)
        self.check_owner(company, current_user)
        await self.company_repository.delete_company(company)


    async def update_visibility(self, company_id: uuid.UUID, is_visible: bool, current_user: User):
        company = await self.get_company_or_404(company_id)
        self.check_owner(company, current_user)
        return await self.company_repository.update_company_visibility(company, is_visible)


    async def get_all_companies(self, skip: int, limit: int) -> tuple[list[Company], int]:

        return await self.company_repository.get_all_companies(skip, limit)


    async def get_company_by_id(self, company_id: uuid.UUID):
        return await self.get_company_or_404(company_id)