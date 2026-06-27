import uuid
from fastapi import HTTPException, status
from app.models.company import Company
from app.models.user import User
from app.repositories.company import CompanyRepository
from app.core.unit_of_work import UnitOfWork


class CompanyService:
    def __init__(self, company_repository: CompanyRepository, uow: UnitOfWork):
        self.company_repository = company_repository
        self.uow = uow


    async def create_company(self, name: str, description: str | None, owner_id: uuid.UUID) -> Company:
        company = await self.company_repository.create_company(name=name, description=description, owner_id=owner_id)
        await self.uow.commit()
        await self.uow.refresh(company)
        return company


    async def get_company_or_404(self, company_id: uuid.UUID) -> Company:
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        return company
    

    def check_owner(self, company: Company, current_user: User) -> None:
        if company.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        


    async def update_company(self, company_id: uuid.UUID, name: str | None, description: str | None, current_user: User) -> Company:
        company = await self.get_company_or_404(company_id)
        self.check_owner(company, current_user)
        company = await self.company_repository.update_company(company, name, description)
        await self.uow.commit()
        return company
    

    async def delete_company(self, company_id: uuid.UUID, current_user: User) -> None:
        company = await self.get_company_or_404(company_id)
        self.check_owner(company, current_user)
        await self.company_repository.delete_company(company)
        await self.uow.commit()


    async def update_visibility(self, company_id: uuid.UUID, is_visible: bool, current_user: User) -> Company:
        company = await self.get_company_or_404(company_id)
        self.check_owner(company, current_user)
        company = await self.company_repository.update_company_visibility(company, is_visible)
        await self.uow.commit()
        return company
    

    async def get_all_companies(self, skip: int, limit: int) -> tuple[list[Company], int]:
        return await self.company_repository.get_all_companies(skip, limit)
    

    async def get_company_by_id(self, company_id: uuid.UUID) -> Company:
        return await self.get_company_or_404(company_id)