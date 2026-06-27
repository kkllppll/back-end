from sqlalchemy.ext.asyncio import AsyncSession


class UnitOfWork:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def commit(self):
        await self.db.commit()

    async def rollback(self):
        await self.db.rollback()

    async def refresh(self, obj):
        await self.db.refresh(obj)