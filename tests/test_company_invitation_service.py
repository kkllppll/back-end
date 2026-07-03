import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from uuid import uuid4
from app.models.company_invitation import CompanyInvitation
from app.models.company import Company
from app.models.user import User
from app.models.enums import InvitationStatus
from app.services.company_invitation import CompanyInvitationService


def make_user():
    user = MagicMock(spec=User)
    user.id = uuid4()
    return user


def make_company(owner_id=None):
    company = MagicMock(spec=Company)
    company.id = uuid4()
    company.owner_id = owner_id or uuid4()
    return company


def make_invitation(company_id=None, invitee_id=None, status=InvitationStatus.pending):
    invitation = MagicMock(spec=CompanyInvitation)
    invitation.id = uuid4()
    invitation.company_id = company_id or uuid4()
    invitation.invitee_id = invitee_id or uuid4()
    invitation.status = status
    return invitation


def make_uow(company_overrides: dict = None, invitation_overrides: dict = None, member_overrides: dict = None):
    uow = MagicMock()
    uow.companies = MagicMock()
    uow.invitations = MagicMock()
    uow.members = MagicMock()

    if company_overrides:
        for method, value in company_overrides.items():
            setattr(uow.companies, method, value)
    if invitation_overrides:
        for method, value in invitation_overrides.items():
            setattr(uow.invitations, method, value)
    if member_overrides:
        for method, value in member_overrides.items():
            setattr(uow.members, method, value)

    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.refresh = AsyncMock()

    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=False)
    return uow


def make_service(company_overrides: dict = None, invitation_overrides: dict = None, member_overrides: dict = None) -> CompanyInvitationService:
    return CompanyInvitationService(uow=make_uow(company_overrides, invitation_overrides, member_overrides))




#checkk send invitation

@pytest.mark.asyncio
async def test_send_invitation_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    invitee_id = uuid4()
    expected = make_invitation(company_id=company.id, invitee_id=invitee_id)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        invitation_overrides={
            "get_pending_invitation": AsyncMock(return_value=None),
            "create_invitation": AsyncMock(return_value=expected),
        },
        member_overrides={"get_member": AsyncMock(return_value=None)},
    )
    result = await service.send_invitation(company.id, invitee_id, owner)

    assert result.invitee_id == invitee_id


@pytest.mark.asyncio
async def test_send_invitation_company_not_found_raises_404():
    owner = make_user()
    service = make_service(company_overrides={"get_company_by_id": AsyncMock(return_value=None)})

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(uuid4(), uuid4(), owner)

    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_send_invitation_not_owner_raises_403():
    owner = make_user()
    other = make_user()
    company = make_company(owner_id=owner.id)

    service = make_service(company_overrides={"get_company_by_id": AsyncMock(return_value=company)})

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(company.id, uuid4(), other)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_send_invitation_to_self_raises_400():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    service = make_service(company_overrides={"get_company_by_id": AsyncMock(return_value=company)})

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(company.id, owner.id, owner)

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_send_invitation_already_member_raises_409():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    invitee_id = uuid4()

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        member_overrides={"get_member": AsyncMock(return_value=MagicMock())},
    )

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(company.id, invitee_id, owner)

    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_send_invitation_duplicate_raises_409():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    invitee_id = uuid4()

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        invitation_overrides={"get_pending_invitation": AsyncMock(return_value=MagicMock())},
        member_overrides={"get_member": AsyncMock(return_value=None)},
    )

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(company.id, invitee_id, owner)

    assert exc.value.status_code == 409







#check accept invitation


@pytest.mark.asyncio
async def test_accept_invitation_success():
    invitee = make_user()
    invitation = make_invitation(invitee_id=invitee.id)

    service = make_service(
        invitation_overrides={
            "get_invitation_by_id": AsyncMock(return_value=invitation),
            "update_invitation_status": AsyncMock(return_value=invitation),
        },
        member_overrides={"create_member": AsyncMock(return_value=MagicMock())},
    )
    result = await service.accept_invitation(invitation.id, invitee)

    assert result.invitee_id == invitee.id


@pytest.mark.asyncio
async def test_accept_invitation_not_invitee_raises_403():
    invitee = make_user()
    other = make_user()
    invitation = make_invitation(invitee_id=invitee.id)

    service = make_service(invitation_overrides={"get_invitation_by_id": AsyncMock(return_value=invitation)})

    with pytest.raises(HTTPException) as exc:
        await service.accept_invitation(invitation.id, other)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_accept_already_accepted_invitation_raises_400():
    invitee = make_user()
    invitation = make_invitation(invitee_id=invitee.id, status=InvitationStatus.accepted)

    service = make_service(invitation_overrides={"get_invitation_by_id": AsyncMock(return_value=invitation)})

    with pytest.raises(HTTPException) as exc:
        await service.accept_invitation(invitation.id, invitee)

    assert exc.value.status_code == 400



#check decline invitation

@pytest.mark.asyncio
async def test_decline_invitation_success():
    invitee = make_user()
    invitation = make_invitation(invitee_id=invitee.id)
    declined = make_invitation(invitee_id=invitee.id, status=InvitationStatus.declined)

    service = make_service(
        invitation_overrides={
            "get_invitation_by_id": AsyncMock(return_value=invitation),
            "update_invitation_status": AsyncMock(return_value=declined),
        }
    )
    result = await service.decline_invitation(invitation.id, invitee)

    assert result.status == InvitationStatus.declined



#cancel invitation check

@pytest.mark.asyncio
async def test_cancel_invitation_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    invitation = make_invitation(company_id=company.id)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        invitation_overrides={
            "get_invitation_by_id": AsyncMock(return_value=invitation),
            "update_invitation_status": AsyncMock(return_value=invitation),
        },
    )
    await service.cancel_invitation(invitation.id, owner)


@pytest.mark.asyncio
async def test_cancel_invitation_not_owner_raises_403():
    owner = make_user()
    other = make_user()
    company = make_company(owner_id=owner.id)
    invitation = make_invitation(company_id=company.id)

    service = make_service(
        company_overrides={"get_company_by_id": AsyncMock(return_value=company)},
        invitation_overrides={"get_invitation_by_id": AsyncMock(return_value=invitation)},
    )

    with pytest.raises(HTTPException) as exc:
        await service.cancel_invitation(invitation.id, other)

    assert exc.value.status_code == 403