import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.unit_of_work import UnitOfWork
from app.repositories.company import CompanyRepository
from app.services.company import CompanyService
from app.schemas.company import (
    CompanyCreateRequest, CompanyDetailResponse,
    CompanyUpdateRequest, CompanyVisibilityRequest, CompaniesListResponse,
)
from app.models.user import User
from app.services.auth import get_current_user
from app.schemas.pagination import PaginationParams



router = APIRouter(prefix="/companies", tags=["companies"])


def get_uow(db: AsyncSession = Depends(get_db)) -> UnitOfWork:
    return UnitOfWork(db)


def get_company_repository(db: AsyncSession = Depends(get_db)) -> CompanyRepository:
    return CompanyRepository(db)


def get_company_service(
    company_repo: CompanyRepository = Depends(get_company_repository),
    uow: UnitOfWork = Depends(get_uow),
) -> CompanyService:
    return CompanyService(company_repository=company_repo, uow=uow)






@router.post("", response_model=CompanyDetailResponse, status_code=status.HTTP_201_CREATED)
async def create_company(
    body: CompanyCreateRequest,
    service: CompanyService = Depends(get_company_service),
    current_user: User = Depends(get_current_user),
):
    return await service.create_company(name=body.name, description=body.description, owner_id=current_user.id)



@router.patch("/{company_id}", response_model=CompanyDetailResponse)
async def update_company(
    company_id: uuid.UUID,
    body: CompanyUpdateRequest,
    service: CompanyService = Depends(get_company_service),
    current_user: User = Depends(get_current_user),
):
    return await service.update_company(company_id=company_id, name=body.name, description=body.description, current_user=current_user)



@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_company(
    company_id: uuid.UUID,
    service: CompanyService = Depends(get_company_service),
    current_user: User = Depends(get_current_user),
):
    await service.delete_company(company_id=company_id, current_user=current_user)



@router.patch("/{company_id}/visibility", response_model=CompanyDetailResponse)
async def update_visibility(
    company_id: uuid.UUID,
    body: CompanyVisibilityRequest,
    service: CompanyService = Depends(get_company_service),
    current_user: User = Depends(get_current_user),
):
    return await service.update_visibility(company_id=company_id, is_visible=body.is_visible, current_user=current_user)



@router.get("", response_model=CompaniesListResponse)
async def get_companies(
    pagination: PaginationParams = Depends(),
    service: CompanyService = Depends(get_company_service),
):
    companies, total = await service.get_all_companies(skip=pagination.skip, limit=pagination.limit)
    return CompaniesListResponse(items=companies, total=total, skip=pagination.skip, limit=pagination.limit)



@router.get("/{company_id}", response_model=CompanyDetailResponse)
async def get_company(
    company_id: uuid.UUID,
    service: CompanyService = Depends(get_company_service),
):
    return await service.get_company_by_id(company_id=company_id)