from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services import user as user_service
from app.schemas.user import UsersListResponse, UserDetailResponse, SignUpRequest, UserUpdateRequest
from app.schemas.pagination import PaginationParams
from fastapi import Depends
from app.services.auth import get_current_user


router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=UsersListResponse)
async def get_users(
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
):
    users, total = await user_service.get_all_users(
        db, skip=pagination.skip, limit=pagination.limit
    )
    return UsersListResponse(users=users, total=total)


@router.get("/{user_id}", response_model=UserDetailResponse)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return UserDetailResponse(user=user)




@router.post("", response_model=UserDetailResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    data: SignUpRequest,
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.create_user(
        db,
        email=data.email,
        username=data.username,
        password=data.password,
    )
    return UserDetailResponse(user=user)





@router.patch("/{user_id}", response_model=UserDetailResponse)
async def update_user(
    user_id: UUID,
    data: UserUpdateRequest,
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.update_user(db, user_id, data.model_dump(exclude_none=True))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return UserDetailResponse(user=user)





@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    deleted = await user_service.delete_user(db, user_id, current_user)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )