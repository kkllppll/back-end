import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from uuid import uuid4
from app.models.membership_request import MembershipRequest
from app.models.company import Company
from app.models.user import User
from app.models.enums import InvitationStatus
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


def make_request(company_id=None, requester_id=None, status=InvitationStatus.pending):
    request = MagicMock(spec=MembershipRequest)
    request.id = uuid4()
    request.company_id = company_id or uuid4()
    request.requester_id = requester_id or uuid4()
    request.status = status
    return request


def make_uow(company_overrides: dict = None, request_overrides: dict = None, member_overrides: dict = None):
    uow = MagicMock()
    uow.companies = MagicMock()
    uow.requests = MagicMock()
    uow.members = MagicMock()

    if company_overrides:
        for method, value in company_overrides.items():
            setattr(uow.companies, method, value)
    if request_overrides:
        for method, value in request_overrides.items():
            setattr(uow.requests, method, value)
    if member_overrides:
        for method, value in member_overrides.items():
            setattr(uow.members, method, value)

    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.refresh = AsyncMock()

    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=False)
    return uow


def make_service(company_overrides: dict = None, request_overrides: dict = None, member_overrides: dict = None) -> MembershipRequestService:
    return MembershipRequestService(uow=make_uow(company_overrides, request_overrides, member_overrides))



##send membership request

@pytest.mark.asyncio
async def test_send_request_success():
    owner = make_user()
    requester = make_user()
    company = make_company(owner_id=owner.id)
    expected = make_request(company_id=company.id, requester_id=requester.id)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        request_overrides={
            "get_pending_membership_request": AsyncMock(return_value=None),
            "create_membership_request": AsyncMock(return_value=expected),
        },
        member_overrides={"get_member": AsyncMock(return_value=None)},
    )
    result = await service.send_membership_request(company.id, requester)

    assert result.requester_id == requester.id


@pytest.mark.asyncio
async def test_send_request_owner_raises_400():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    service = make_service(company_overrides={"get_company_by_id": AsyncMock(return_value=company)})

    with pytest.raises(HTTPException) as exc:
        await service.send_membership_request(company.id, owner)

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_send_request_already_member_raises_409():
    owner = make_user()
    requester = make_user()
    company = make_company(owner_id=owner.id)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        member_overrides={"get_member": AsyncMock(return_value=MagicMock())},
    )

    with pytest.raises(HTTPException) as exc:
        await service.send_membership_request(company.id, requester)

    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_send_request_duplicate_raises_409():
    owner = make_user()
    requester = make_user()
    company = make_company(owner_id=owner.id)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        request_overrides={"get_pending_membership_request": AsyncMock(return_value=MagicMock())},
        member_overrides={"get_member": AsyncMock(return_value=None)},
    )

    with pytest.raises(HTTPException) as exc:
        await service.send_membership_request(company.id, requester)

    assert exc.value.status_code == 409






#check cancel membership request

@pytest.mark.asyncio
async def test_cancel_request_success():
    requester = make_user()
    request = make_request(requester_id=requester.id)

    service = make_service(
        request_overrides={
            "get_membership_request_by_id": AsyncMock(return_value=request),
            "update_membership_request_status": AsyncMock(return_value=request),
        }
    )
    await service.cancel_membership_request(request.id, requester)


@pytest.mark.asyncio
async def test_cancel_request_not_requester_raises_403():
    requester = make_user()
    other = make_user()
    request = make_request(requester_id=requester.id)

    service = make_service(request_overrides={"get_membership_request_by_id": AsyncMock(return_value=request)})

    with pytest.raises(HTTPException) as exc:
        await service.cancel_membership_request(request.id, other)

    assert exc.value.status_code == 403






#check accept membership request

@pytest.mark.asyncio
async def test_accept_request_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    request = make_request(company_id=company.id)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        request_overrides={
            "get_membership_request_by_id": AsyncMock(return_value=request),
            "update_membership_request_status": AsyncMock(return_value=request),
        },
        member_overrides={"create_member": AsyncMock(return_value=MagicMock())},
    )
    result = await service.accept_membership_request(request.id, owner)

    assert result is not None


@pytest.mark.asyncio
async def test_accept_request_not_owner_raises_403():
    owner = make_user()
    other = make_user()
    company = make_company(owner_id=owner.id)
    request = make_request(company_id=company.id)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        request_overrides={"get_membership_request_by_id": AsyncMock(return_value=request)},
    )

    with pytest.raises(HTTPException) as exc:
        await service.accept_membership_request(request.id, other)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_accept_already_accepted_request_raises_400():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    request = make_request(company_id=company.id, status=InvitationStatus.accepted)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        request_overrides={"get_membership_request_by_id": AsyncMock(return_value=request)},
    )

    with pytest.raises(HTTPException) as exc:
        await service.accept_membership_request(request.id, owner)

    assert exc.value.status_code == 400








#decline  membership request 

@pytest.mark.asyncio
async def test_decline_request_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    request = make_request(company_id=company.id)
    declined = make_request(company_id=company.id, status=InvitationStatus.declined)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        request_overrides={
            "get_membership_request_by_id": AsyncMock(return_value=request),
            "update_membership_request_status": AsyncMock(return_value=declined),
        },
    )
    result = await service.decline_membership_request(request.id, owner)

    assert result.status == InvitationStatus.declined