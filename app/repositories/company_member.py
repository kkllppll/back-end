import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from app.models.company_member import CompanyMember
from app.models.enums import CompanyRole


class CompanyMemberRepository:
    def __init__(self, db: AsyncSession):
        self.db = db



    async def create_member(self, company_id: uuid.UUID, user_id: uuid.UUID) -> CompanyMember:
        member = CompanyMember(company_id=company_id, user_id=user_id)
        self.db.add(member)
        return member
    


    async def get_member(self, company_id: uuid.UUID, user_id: uuid.UUID) -> CompanyMember | None:
        result = await self.db.execute(
            select(CompanyMember).where(
                CompanyMember.company_id == company_id,
                CompanyMember.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()
    


    async def delete_member(self, company_id: uuid.UUID, user_id: uuid.UUID) -> None:
        await self.db.execute(
            delete(CompanyMember).where(
                CompanyMember.company_id == company_id,
                CompanyMember.user_id == user_id,
            )
        )



    async def get_members_by_company(self, company_id: uuid.UUID, skip: int, limit: int) -> tuple[list[CompanyMember], int]:
        total_result = await self.db.execute(
            select(func.count()).select_from(CompanyMember).where(
                CompanyMember.company_id == company_id
            )
        )
        total = total_result.scalar_one()
        result = await self.db.execute(
            select(CompanyMember)
            .where(CompanyMember.company_id == company_id)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total
    

    async def get_admins(self, company_id: uuid.UUID, skip: int, limit: int) -> tuple[list[CompanyMember], int]:
        total_result = await self.db.execute(
            select(func.count()).select_from(CompanyMember).where(
                CompanyMember.company_id == company_id,
                CompanyMember.role == CompanyRole.admin
            )
        )
        total = total_result.scalar_one()
        result = await self.db.execute(
            select(CompanyMember)
            .where(
                CompanyMember.company_id == company_id,
                CompanyMember.role == CompanyRole.admin
            )
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total