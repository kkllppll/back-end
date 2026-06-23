from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.user import User
from sqlalchemy import select, func, update, delete
from uuid import UUID




async def get_all_users(session: AsyncSession, skip: int = 0, limit: int = 10):
    result = await session.execute(
        select(User).offset(skip).limit(limit)
    )
    users = result.scalars().all()

    count_result = await session.execute(select(func.count()).select_from(User))
    total = count_result.scalar()

    return users, total




async def get_user_by_id(session: AsyncSession, user_id: UUID):
    result = await session.execute(
        select(User).where(User.id == user_id)
    )
    return result.scalar_one_or_none()


async def create_user(session: AsyncSession, email: str, username: str, hashed_password: str):
    user = User(
        email=email,
        username=username,
        hashed_password=hashed_password,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user





async def update_user(session: AsyncSession, user_id: UUID, data: dict) -> User | None:
    await session.execute(
        update(User).where(User.id == user_id).values(**data)
    )
    await session.commit()
    return await get_user_by_id(session, user_id)




async def delete_user(session: AsyncSession, user_id: UUID):
    result = await session.execute(
        delete(User).where(User.id == user_id)
    )
    await session.commit()
    return result.rowcount > 0