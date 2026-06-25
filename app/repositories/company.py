import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.company import Company
from sqlalchemy import select, func


class CompanyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_company(self, name: str, description: str | None, owner_id: uuid.UUID):

        company = Company(name=name, description=description, owner_id=owner_id)
        self.db.add(company)
        await self.db.commit()
        await self.db.refresh(company)
        return company





    async def get_company_by_id(self, company_id: uuid.UUID):
        result = await self.db.execute(select(Company).where(Company.id == company_id))
        return result.scalar_one_or_none()



    async def update_company(self, company: Company, name: str | None, description: str | None):
        if name is not None:
            company.name = name
        if description is not None:
            company.description = description
        await self.db.commit()
        await self.db.refresh(company)
        return company



    async def delete_company(self, company: Company):
        await self.db.delete(company)
        await self.db.commit()





    async def update_company_visibility (self, company: Company, is_visible: bool):
        company.is_visible = is_visible
        await self.db.commit()
        await self.db.refresh(company)
        return company




    async def get_all_companies(self, skip: int, limit: int) -> tuple[list[Company], int]:

        total_result = await self.db.execute(select(func.count()).select_from(Company))
        total = total_result.scalar_one()

        result = await self.db.execute(select(Company).offset(skip).limit(limit))
        companies = result.scalars().all()

        return list(companies), total