import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from uuid import uuid4
from app.models.membership_request import MembershipRequest
from app.models.company import Company
from app.models.user import User
from app.models.enums import MembershipRequestStatus
from app.services.membership_request import MembershipRequestService


def make_user():
    user = MagicMock(spec=User)
    user.id = uuid4()
    return user


def make_company(owner_id=None):
    company = MagicMock(spec=Company)
    company.id = uuid4()
    company.owner_id = owner_id or uuid4()
    return company


def make_request(company_id=None, requester_id=None, status=MembershipRequestStatus.pending):
    request = MagicMock(spec=MembershipRequest)
    request.id = uuid4()
    request.company_id = company_id or uuid4()
    request.requester_id = requester_id or uuid4()
    request.status = status
    return request

def make_uow():
    uow = MagicMock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.refresh = AsyncMock()
    return uow



def make_service(company_repo=None, request_repo=None, member_repo=None) -> MembershipRequestService:
    return MembershipRequestService(
        company_repository=company_repo or MagicMock(),
        request_repository=request_repo or MagicMock(),
        member_repository=member_repo or MagicMock(),
        uow=make_uow()
    )




##send membership request

@pytest.mark.asyncio
async def test_send_request_success():
    owner = make_user()
    requester = make_user()
    company = make_company(owner_id=owner.id)
    expected = make_request(company_id=company.id, requester_id=requester.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=None)
    request_repo = MagicMock()
    request_repo.get_pending_membership_request = AsyncMock(return_value=None)
    request_repo.create_membership_request = AsyncMock(return_value=expected)

    service = make_service(company_repo=company_repo, request_repo=request_repo, member_repo=member_repo)
    result = await service.send_membership_request(company.id, requester)

    assert result.requester_id == requester.id


@pytest.mark.asyncio
async def test_send_request_owner_raises_400():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)

    service = make_service(company_repo=company_repo)

    with pytest.raises(HTTPException) as exc:
        await service.send_membership_request(company.id, owner)

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_send_request_already_member_raises_409():
    owner = make_user()
    requester = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=MagicMock())

    service = make_service(company_repo=company_repo, member_repo=member_repo)

    with pytest.raises(HTTPException) as exc:
        await service.send_membership_request(company.id, requester)

    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_send_request_duplicate_raises_409():
    owner = make_user()
    requester = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=None)
    request_repo = MagicMock()
    request_repo.get_pending_membership_request = AsyncMock(return_value=MagicMock())

    service = make_service(company_repo=company_repo, request_repo=request_repo, member_repo=member_repo)

    with pytest.raises(HTTPException) as exc:
        await service.send_membership_request(company.id, requester)

    assert exc.value.status_code == 409






#check cancel membership request

@pytest.mark.asyncio
async def test_cancel_request_success():
    requester = make_user()
    request = make_request(requester_id=requester.id)

    request_repo = MagicMock()
    request_repo.get_membership_request_by_id = AsyncMock(return_value=request)
    request_repo.update_membership_request_status = AsyncMock(return_value=request)

    service = make_service(request_repo=request_repo)
    await service.cancel_membership_request(request.id, requester)


@pytest.mark.asyncio
async def test_cancel_request_not_requester_raises_403():
    requester = make_user()
    other = make_user()
    request = make_request(requester_id=requester.id)

    request_repo = MagicMock()
    request_repo.get_membership_request_by_id = AsyncMock(return_value=request)

    service = make_service(request_repo=request_repo)

    with pytest.raises(HTTPException) as exc:
        await service.cancel_membership_request(request.id, other)

    assert exc.value.status_code == 403






#check accept membership request

@pytest.mark.asyncio
async def test_accept_request_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    request = make_request(company_id=company.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    request_repo = MagicMock()
    request_repo.get_membership_request_by_id = AsyncMock(return_value=request)
    request_repo.update_membership_request_status = AsyncMock(return_value=request)
    member_repo = MagicMock()
    member_repo.create_member = AsyncMock(return_value=MagicMock())

    service = make_service(company_repo=company_repo, request_repo=request_repo, member_repo=member_repo)
    result = await service.accept_membership_request(request.id, owner)

    assert result is not None


@pytest.mark.asyncio
async def test_accept_request_not_owner_raises_403():
    owner = make_user()
    other = make_user()
    company = make_company(owner_id=owner.id)
    request = make_request(company_id=company.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    request_repo = MagicMock()
    request_repo.get_membership_request_by_id = AsyncMock(return_value=request)

    service = make_service(company_repo=company_repo, request_repo=request_repo)

    with pytest.raises(HTTPException) as exc:
        await service.accept_membership_request(request.id, other)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_accept_already_accepted_request_raises_400():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    request = make_request(company_id=company.id, status=MembershipRequestStatus.accepted)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    request_repo = MagicMock()
    request_repo.get_membership_request_by_id = AsyncMock(return_value=request)

    service = make_service(company_repo=company_repo, request_repo=request_repo)

    with pytest.raises(HTTPException) as exc:
        await service.accept_membership_request(request.id, owner)

    assert exc.value.status_code == 400








#decline  membership request 

@pytest.mark.asyncio
async def test_decline_request_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    request = make_request(company_id=company.id)
    declined = make_request(company_id=company.id, status=MembershipRequestStatus.declined)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    request_repo = MagicMock()
    request_repo.get_membership_request_by_id = AsyncMock(return_value=request)
    request_repo.update_membership_request_status = AsyncMock(return_value=declined)

    service = make_service(company_repo=company_repo, request_repo=request_repo)
    result = await service.decline_membership_request(request.id, owner)

    assert result.status == MembershipRequestStatus.declined