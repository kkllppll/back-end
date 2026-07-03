import pytest
from app.models.company import Company
from app.models.user import User
from app.services.company import CompanyService
from datetime import datetime, timezone
from fastapi import HTTPException
from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock

'''
import app.models.company_invitation  
import app.models.membership_request   
import app.models.company_member
'''       




# fixtures

def make_company(owner_id=None):
    return Company(
        id=uuid4(),
        name="Test Company",
        description="Test desc",
        is_visible=True,
        owner_id=owner_id or uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )


def make_user():
    user = MagicMock(spec=User)
    user.id = uuid4()
    return user


def make_uow(repo_overrides: dict = None):
    uow = MagicMock()
    uow.companies = MagicMock()
    if repo_overrides:
        for method, value in repo_overrides.items():
            setattr(uow.companies, method, value)

    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.refresh = AsyncMock()


    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=False)
    return uow



def make_service(repo_overrides: dict = None) -> CompanyService:
    return CompanyService(uow=make_uow(repo_overrides))








#tests


@pytest.mark.asyncio
async def test_create_company_sets_owner_id():
    user = make_user()
    expected = make_company(owner_id=user.id)
 
    service = make_service({"create_company": AsyncMock(return_value=expected)})
    result = await service.create_company(name="Test", description=None, owner_id=user.id)
 
    assert result.owner_id == user.id
 
 
@pytest.mark.asyncio
async def test_get_company_or_404_returns_company():
    company = make_company()
 
    service = make_service({"get_company_by_id": AsyncMock(return_value=company)})
    result = await service.get_company_or_404(company.id)
 
    assert result.id == company.id
 
 
@pytest.mark.asyncio
async def test_get_company_or_404_raises_404():
    service = make_service({"get_company_by_id": AsyncMock(return_value=None)})
 
    with pytest.raises(HTTPException) as exc:
        await service.get_company_or_404(uuid4())
 
    assert exc.value.status_code == 404
 
 
@pytest.mark.asyncio
async def test_update_company_owner_success():
    user = make_user()
    company = make_company(owner_id=user.id)
    updated = make_company(owner_id=user.id)
    updated.name = "New Name"
 
    service = make_service({
        "get_company_by_id": AsyncMock(return_value=company),
        "update_company": AsyncMock(return_value=updated),
    })
    result = await service.update_company(company.id, name="New Name", description=None, current_user=user)
 
    assert result.name == "New Name"
 
 
@pytest.mark.asyncio
async def test_update_company_not_owner_raises_403():
    owner = make_user()
    other_user = make_user()
    company = make_company(owner_id=owner.id)
 
    service = make_service({"get_company_by_id": AsyncMock(return_value=company)})
 
    with pytest.raises(HTTPException) as exc:
        await service.update_company(company.id, name="Hack", description=None, current_user=other_user)
 
    assert exc.value.status_code == 403
 
 
@pytest.mark.asyncio
async def test_delete_company_owner_success():
    user = make_user()
    company = make_company(owner_id=user.id)
 
    service = make_service({
        "get_company_by_id": AsyncMock(return_value=company),
        "delete_company": AsyncMock(),
    })
    await service.delete_company(company.id, current_user=user)
 
 
@pytest.mark.asyncio
async def test_delete_company_not_owner_raises_403():
    owner = make_user()
    other_user = make_user()
    company = make_company(owner_id=owner.id)
 
    service = make_service({"get_company_by_id": AsyncMock(return_value=company)})
 
    with pytest.raises(HTTPException) as exc:
        await service.delete_company(company.id, current_user=other_user)
 
    assert exc.value.status_code == 403
 
 
@pytest.mark.asyncio
async def test_update_visibility_owner_success():
    user = make_user()
    company = make_company(owner_id=user.id)
    updated = make_company(owner_id=user.id)
    updated.is_visible = False
 
    service = make_service({
        "get_company_by_id": AsyncMock(return_value=company),
        "update_company_visibility": AsyncMock(return_value=updated),
    })
    result = await service.update_visibility(company.id, is_visible=False, current_user=user)
 
    assert result.is_visible is False
 
 
@pytest.mark.asyncio
async def test_update_visibility_not_owner_raises_403():
    owner = make_user()
    other_user = make_user()
    company = make_company(owner_id=owner.id)
 
    service = make_service({"get_company_by_id": AsyncMock(return_value=company)})
 
    with pytest.raises(HTTPException) as exc:
        await service.update_visibility(company.id, is_visible=False, current_user=other_user)
 
    assert exc.value.status_code == 403