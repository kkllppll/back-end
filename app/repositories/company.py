import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.company import Company
from sqlalchemy import select, func



async def create_company( db: AsyncSession, name: str, description: str | None, owner_id: uuid.UUID):

    company = Company(name=name, description=description, owner_id=owner_id)
    db.add(company)
    await db.commit()
    await db.refresh(company)
    return company





async def get_company_by_id(db: AsyncSession, company_id: uuid.UUID):
    result = await db.execute(select(Company).where(Company.id == company_id))
    return result.scalar_one_or_none()



async def update_company( db: AsyncSession, company: Company, name: str | None, description: str | None):
    if name is not None:
        company.name = name
    if description is not None:
        company.description = description
    await db.commit()
    await db.refresh(company)
    return company



async def delete_company(db: AsyncSession, company: Company):
    await db.delete(company)
    await db.commit()





async def update_company_visibility (db: AsyncSession, company: Company, is_visible: bool):
    company.is_visible = is_visible
    await db.commit()
    await db.refresh(company)
    return company




async def get_all_companies(db: AsyncSession, skip: int, limit: int) -> tuple[list[Company], int]:
    
    total_result = await db.execute(select(func.count()).select_from(Company))
    total = total_result.scalar_one()

    result = await db.execute(select(Company).offset(skip).limit(limit))
    companies = result.scalars().all()

    return list(companies), total