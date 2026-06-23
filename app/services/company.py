import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import company as company_repo
from app.models.company import Company
from fastapi import HTTPException, status
from app.models.user import User


async def create_company( db: AsyncSession, name: str, description: str | None, owner_id: uuid.UUID):

    return await company_repo.create_company(
        db=db, name=name, description=description, owner_id=owner_id
    )





async def get_company_or_404(db: AsyncSession, company_id: uuid.UUID):
    company = await company_repo.get_company_by_id(db, company_id)
    if not company:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
    return company


def check_owner(company: Company, current_user: User):
    if company.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    

async def update_company( db: AsyncSession, company_id: uuid.UUID, name: str | None, description: str | None, current_user: User):
    company = await get_company_or_404(db, company_id)
    check_owner(company, current_user)
    return await company_repo.update_company(db, company, name, description)


async def delete_company(db: AsyncSession, company_id: uuid.UUID, current_user: User):
    company = await get_company_or_404(db, company_id)
    check_owner(company, current_user)
    await company_repo.delete_company(db, company)


async def update_visibility(db: AsyncSession, company_id: uuid.UUID, is_visible: bool, current_user: User):
    company = await get_company_or_404(db, company_id)
    check_owner(company, current_user)
    return await company_repo.update_company_visibility(db, company, is_visible)


async def get_all_companies(db: AsyncSession, skip: int, limit: int) -> tuple[list[Company], int]:

    return await company_repo.get_all_companies(db, skip, limit)


async def get_company_by_id(db: AsyncSession, company_id: uuid.UUID):
    return await get_company_or_404(db, company_id)