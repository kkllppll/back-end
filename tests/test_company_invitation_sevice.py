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


def make_uow():
    uow = MagicMock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.refresh = AsyncMock()
    return uow


def make_service(company_repo=None, invitation_repo=None, member_repo=None) -> CompanyInvitationService:
    return CompanyInvitationService(
        company_repository=company_repo or MagicMock(),
        invitation_repository=invitation_repo or MagicMock(),
        member_repository=member_repo or MagicMock(),
        uow=make_uow(),
    )




#checkk send invitation

@pytest.mark.asyncio
async def test_send_invitation_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    invitee_id = uuid4()
    expected = make_invitation(company_id=company.id, invitee_id=invitee_id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    invitation_repo = MagicMock()
    invitation_repo.get_pending_invitation = AsyncMock(return_value=None)
    invitation_repo.create_invitation = AsyncMock(return_value=expected)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=None)

    service = make_service(company_repo, invitation_repo, member_repo)
    result = await service.send_invitation(company.id, invitee_id, owner)

    assert result.invitee_id == invitee_id


@pytest.mark.asyncio
async def test_send_invitation_company_not_found_raises_404():
    owner = make_user()
    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=None)

    service = make_service(company_repo=company_repo)

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(uuid4(), uuid4(), owner)

    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_send_invitation_not_owner_raises_403():
    owner = make_user()
    other = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)

    service = make_service(company_repo=company_repo)

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(company.id, uuid4(), other)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_send_invitation_to_self_raises_400():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)

    service = make_service(company_repo=company_repo)

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(company.id, owner.id, owner)

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_send_invitation_already_member_raises_409():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    invitee_id = uuid4()

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=MagicMock())

    service = make_service(company_repo=company_repo, member_repo=member_repo)

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(company.id, invitee_id, owner)

    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_send_invitation_duplicate_raises_409():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    invitee_id = uuid4()

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=None)
    invitation_repo = MagicMock()
    invitation_repo.get_pending_invitation = AsyncMock(return_value=MagicMock())

    service = make_service(company_repo=company_repo, invitation_repo=invitation_repo, member_repo=member_repo)

    with pytest.raises(HTTPException) as exc:
        await service.send_invitation(company.id, invitee_id, owner)

    assert exc.value.status_code == 409






#check accept invitation


@pytest.mark.asyncio
async def test_accept_invitation_success():
    invitee = make_user()
    invitation = make_invitation(invitee_id=invitee.id)

    invitation_repo = MagicMock()
    invitation_repo.get_invitation_by_id = AsyncMock(return_value=invitation)
    invitation_repo.update_invitation_status = AsyncMock(return_value=invitation)
    member_repo = MagicMock()
    member_repo.create_member = AsyncMock(return_value=MagicMock())

    service = make_service(invitation_repo=invitation_repo, member_repo=member_repo)
    result = await service.accept_invitation(invitation.id, invitee)

    assert result.invitee_id == invitee.id


@pytest.mark.asyncio
async def test_accept_invitation_not_invitee_raises_403():
    invitee = make_user()
    other = make_user()
    invitation = make_invitation(invitee_id=invitee.id)

    invitation_repo = MagicMock()
    invitation_repo.get_invitation_by_id = AsyncMock(return_value=invitation)

    service = make_service(invitation_repo=invitation_repo)

    with pytest.raises(HTTPException) as exc:
        await service.accept_invitation(invitation.id, other)

    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_accept_already_accepted_invitation_raises_400():
    invitee = make_user()
    invitation = make_invitation(invitee_id=invitee.id, status=InvitationStatus.accepted)

    invitation_repo = MagicMock()
    invitation_repo.get_invitation_by_id = AsyncMock(return_value=invitation)

    service = make_service(invitation_repo=invitation_repo)

    with pytest.raises(HTTPException) as exc:
        await service.accept_invitation(invitation.id, invitee)

    assert exc.value.status_code == 400


#check decline invitation

@pytest.mark.asyncio
async def test_decline_invitation_success():
    invitee = make_user()
    invitation = make_invitation(invitee_id=invitee.id)
    declined = make_invitation(invitee_id=invitee.id, status=InvitationStatus.declined)

    invitation_repo = MagicMock()
    invitation_repo.get_invitation_by_id = AsyncMock(return_value=invitation)
    invitation_repo.update_invitation_status = AsyncMock(return_value=declined)

    service = make_service(invitation_repo=invitation_repo)
    result = await service.decline_invitation(invitation.id, invitee)

    assert result.status == InvitationStatus.declined



#cancel invitation check

@pytest.mark.asyncio
async def test_cancel_invitation_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    invitation = make_invitation(company_id=company.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    invitation_repo = MagicMock()
    invitation_repo.get_invitation_by_id = AsyncMock(return_value=invitation)
    invitation_repo.update_invitation_status = AsyncMock(return_value=invitation)

    service = make_service(company_repo=company_repo, invitation_repo=invitation_repo)
    await service.cancel_invitation(invitation.id, owner)


@pytest.mark.asyncio
async def test_cancel_invitation_not_owner_raises_403():
    owner = make_user()
    other = make_user()
    company = make_company(owner_id=owner.id)
    invitation = make_invitation(company_id=company.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    invitation_repo = MagicMock()
    invitation_repo.get_invitation_by_id = AsyncMock(return_value=invitation)

    service = make_service(company_repo=company_repo, invitation_repo=invitation_repo)

    with pytest.raises(HTTPException) as exc:
        await service.cancel_invitation(invitation.id, other)

    assert exc.value.status_code == 403