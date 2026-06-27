import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from uuid import uuid4
from app.models.company_member import CompanyMember
from app.models.company import Company
from app.models.user import User
from app.services.company_member import CompanyMemberService


def make_user():
    user = MagicMock(spec=User)
    user.id = uuid4()
    return user


def make_company(owner_id=None):
    company = MagicMock(spec=Company)
    company.id = uuid4()
    company.owner_id = owner_id or uuid4()
    return company

def make_uow():
    uow = MagicMock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.refresh = AsyncMock()
    return uow


def make_service(company_repo=None, member_repo=None) -> CompanyMemberService:
    return CompanyMemberService(
        company_repository=company_repo or MagicMock(),
        member_repository=member_repo or MagicMock(),
        uow=make_uow(),
    )


#check remove member

@pytest.mark.asyncio
async def test_remove_member_success():
    owner = make_user()
    member_user = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=MagicMock())
    member_repo.delete_member = AsyncMock()

    service = make_service(company_repo, member_repo)
    await service.remove_member(company.id, member_user.id, owner)


@pytest.mark.asyncio
async def test_remove_member_not_owner_raises_403():
    owner = make_user()
    other = make_user()
    member_user = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)

    service = make_service(company_repo=company_repo)

    with pytest.raises(HTTPException) as exc:
        await service.remove_member(company.id, member_user.id, other)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_remove_owner_self_raises_400():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)

    service = make_service(company_repo=company_repo)

    with pytest.raises(HTTPException) as exc:
        await service.remove_member(company.id, owner.id, owner)

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_remove_member_not_found_raises_404():
    owner = make_user()
    member_user = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=None)

    service = make_service(company_repo=company_repo, member_repo=member_repo)

    with pytest.raises(HTTPException) as exc:
        await service.remove_member(company.id, member_user.id, owner)

    assert exc.value.status_code == 404



#leave company check

@pytest.mark.asyncio
async def test_leave_company_success():
    owner = make_user()
    member_user = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=MagicMock())
    member_repo.delete_member = AsyncMock()

    service = make_service(company_repo, member_repo)
    await service.leave_company(company.id, member_user)


@pytest.mark.asyncio
async def test_leave_company_owner_raises_400():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)

    service = make_service(company_repo=company_repo)

    with pytest.raises(HTTPException) as exc:
        await service.leave_company(company.id, owner)

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_leave_company_not_member_raises_404():
    owner = make_user()
    non_member = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=None)

    service = make_service(company_repo=company_repo, member_repo=member_repo)

    with pytest.raises(HTTPException) as exc:
        await service.leave_company(company.id, non_member)

    assert exc.value.status_code == 404
