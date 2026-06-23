import pytest
from app.models.company import Company
from app.models.user import User
from datetime import datetime, timezone
from fastapi import HTTPException
from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock, patch




#fixtures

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



#company tests

@pytest.mark.asyncio
async def test_create_company_sets_owner_id():
    from app.services.company import create_company

    mock_db = AsyncMock()
    user = make_user()
    expected = make_company(owner_id=user.id)

    with patch("app.services.company.company_repo.create_company", new=AsyncMock(return_value=expected)):
        result = await create_company(mock_db, name="Test", description=None, owner_id=user.id)

    assert result.owner_id == user.id




@pytest.mark.asyncio
async def test_get_company_or_404_returns_company():
    from app.services.company import get_company_or_404

    mock_db = AsyncMock()
    company = make_company()

    with patch("app.services.company.company_repo.get_company_by_id", new=AsyncMock(return_value=company)):
        result = await get_company_or_404(mock_db, company.id)

    assert result.id == company.id



@pytest.mark.asyncio
async def test_get_company_or_404_raises_404():
    from app.services.company import get_company_or_404

    mock_db = AsyncMock()

    with patch("app.services.company.company_repo.get_company_by_id", new=AsyncMock(return_value=None)):
        with pytest.raises(HTTPException) as exc:
            await get_company_or_404(mock_db, uuid4())

    assert exc.value.status_code == 404




@pytest.mark.asyncio
async def test_update_company_owner_success():
    from app.services.company import update_company

    mock_db = AsyncMock()
    user = make_user()
    company = make_company(owner_id=user.id)
    updated = make_company(owner_id=user.id)
    updated.name = "New Name"

    with patch("app.services.company.company_repo.get_company_by_id", new=AsyncMock(return_value=company)):
        with patch("app.services.company.company_repo.update_company", new=AsyncMock(return_value=updated)):
            result = await update_company(mock_db, company.id, name="New Name", description=None, current_user=user)

    assert result.name == "New Name"



@pytest.mark.asyncio
async def test_update_company_not_owner_raises_403():
    from app.services.company import update_company

    mock_db = AsyncMock()
    owner = make_user()
    other_user = make_user()
    company = make_company(owner_id=owner.id)

    with patch("app.services.company.company_repo.get_company_by_id", new=AsyncMock(return_value=company)):
        with pytest.raises(HTTPException) as exc:
            await update_company(mock_db, company.id, name="Hack", description=None, current_user=other_user)

    assert exc.value.status_code == 403




@pytest.mark.asyncio
async def test_delete_company_owner_success():
    from app.services.company import delete_company

    mock_db = AsyncMock()
    user = make_user()
    company = make_company(owner_id=user.id)

    with patch("app.services.company.company_repo.get_company_by_id", new=AsyncMock(return_value=company)):
        with patch("app.services.company.company_repo.delete_company", new=AsyncMock()):
            await delete_company(mock_db, company.id, current_user=user)


@pytest.mark.asyncio
async def test_delete_company_not_owner_raises_403():
    from app.services.company import delete_company

    mock_db = AsyncMock()
    owner = make_user()
    other_user = make_user()
    company = make_company(owner_id=owner.id)

    with patch("app.services.company.company_repo.get_company_by_id", new=AsyncMock(return_value=company)):
        with pytest.raises(HTTPException) as exc:
            await delete_company(mock_db, company.id, current_user=other_user)

    assert exc.value.status_code == 403


#update_visibility (hidden/ visible to all)

@pytest.mark.asyncio
async def test_update_visibility_owner_success():
    from app.services.company import update_visibility

    mock_db = AsyncMock()
    user = make_user()
    company = make_company(owner_id=user.id)
    updated = make_company(owner_id=user.id)
    updated.is_visible = False

    with patch("app.services.company.company_repo.get_company_by_id", new=AsyncMock(return_value=company)):
        with patch("app.services.company.company_repo.update_company_visibility", new=AsyncMock(return_value=updated)):
            result = await update_visibility(mock_db, company.id, is_visible=False, current_user=user)

    assert result.is_visible is False



@pytest.mark.asyncio
async def test_update_visibility_not_owner_raises_403():
    from app.services.company import update_visibility

    mock_db = AsyncMock()
    owner = make_user()
    other_user = make_user()
    company = make_company(owner_id=owner.id)

    with patch("app.services.company.company_repo.get_company_by_id", new=AsyncMock(return_value=company)):
        with pytest.raises(HTTPException) as exc:
            await update_visibility(mock_db, company.id, is_visible=False, current_user=other_user)

    assert exc.value.status_code == 403