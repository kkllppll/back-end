from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services import company as company_service
from app.schemas.company import CompanyCreateRequest, CompanyDetailResponse, CompanyUpdateRequest, CompanyVisibilityRequest, CompaniesListResponse
from app.models.user import User
from app.services.auth import get_current_user
from app.schemas.company import CompaniesListResponse
from app.schemas.pagination import PaginationParams
import uuid

router = APIRouter(prefix="/companies", tags=["companies"])




@router.post("", response_model=CompanyDetailResponse, status_code=status.HTTP_201_CREATED)
async def create_company(
    body: CompanyCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await company_service.create_company(
        db=db,
        name=body.name,
        description=body.description,
        owner_id=current_user.id,
    )



@router.patch("/{company_id}", response_model=CompanyDetailResponse)
async def update_company(
    company_id: uuid.UUID,
    body: CompanyUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await company_service.update_company(
        db=db, company_id=company_id, name=body.name,
        description=body.description, current_user=current_user,
    )


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_company(
    company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await company_service.delete_company(db=db, company_id=company_id, current_user=current_user)



@router.patch("/{company_id}/visibility", response_model=CompanyDetailResponse)
async def update_visibility(
    company_id: uuid.UUID,
    body: CompanyVisibilityRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await company_service.update_visibility(
        db=db, company_id=company_id, is_visible=body.is_visible, current_user=current_user,
    )




@router.get("", response_model=CompaniesListResponse)
async def get_companies(
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
):
    companies, total = await company_service.get_all_companies(
        db=db, skip=pagination.skip, limit=pagination.limit
    )
    return CompaniesListResponse(
        items=companies, total=total, skip=pagination.skip, limit=pagination.limit
    )


@router.get("/{company_id}", response_model=CompanyDetailResponse)
async def get_company(company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    return await company_service.get_company_by_id(db=db, company_id=company_id)