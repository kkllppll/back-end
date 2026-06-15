from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import user as user_repo
from app.core.security import hash_password
from app.models.user import User
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, DBAPIError
import logging
from uuid import UUID

logger = logging.getLogger(__name__)






async def get_all_users(session: AsyncSession, skip: int = 0, limit: int = 10):
    return await user_repo.get_all_users(session, skip=skip, limit=limit)


async def get_user_by_id(session: AsyncSession, user_id: UUID):
    return await user_repo.get_user_by_id(session, user_id)


async def create_user(session: AsyncSession, email: str, username: str, password: str) -> User:
    hashed = hash_password(password)
    try:
        user = await user_repo.create_user(session, email=email, username=username, hashed_password=hashed)
        logger.info(f"User created: id={user.id}, email={user.email}, username={user.username}")
        return user
    except (IntegrityError, DBAPIError):
        await session.rollback()
        logger.warning(f"Failed to create user: email={email}, username={username} — already exists")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email or username already exists",
        )


async def update_user(session: AsyncSession, user_id: UUID, data: dict):
    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )
    try:
        user = await user_repo.update_user(session, user_id, data)
        if user:
            logger.info(f"User updated: id={user_id}, fields={list(data.keys())}")
        else:
            logger.warning(f"Failed to update user: id={user_id} — not found")
        return user
    except (IntegrityError, DBAPIError):
        await session.rollback()
        logger.warning(f"Failed to update user: id={user_id} duplicate email or username")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email or username already exists",
        )


async def delete_user(session: AsyncSession, user_id, current_user) -> bool:
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own account",
        )
    deleted = await user_repo.delete_user(session, user_id)
    if deleted:
        logger.info(f"User deleted: id={user_id}")
    else:
        logger.warning(f"Failed to delete user: id={user_id} — not found")
    return deleted