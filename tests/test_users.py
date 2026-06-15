from unittest.mock import AsyncMock, patch, MagicMock
from fastapi import HTTPException
from app.models.user import User
from datetime import datetime, timezone
from uuid import uuid4
import pytest





MOCK_USER = User(
    id=uuid4(),
    email="test@example.com",
    username="testuser",
    hashed_password="hashed",
    is_active=True,
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
)

user_id = str(uuid4())


##tests to ensure CRUD

def test_get_users(client):
    with patch("app.services.user.get_all_users", new=AsyncMock(return_value=([MOCK_USER], 1))):
        response = client.get("/users")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_get_user_by_id(client):
    with patch("app.services.user.get_user_by_id", new=AsyncMock(return_value=MOCK_USER)):
        response = client.get(f"/users/{MOCK_USER.id}")
    assert response.status_code == 200


def test_get_user_not_found(client):
    with patch("app.services.user.get_user_by_id", new=AsyncMock(return_value=None)):
        response = client.get(f"/users/{uuid4()}")
    assert response.status_code == 404



def test_create_user_endpoint(client):
    with patch("app.services.user.create_user", new=AsyncMock(return_value=MOCK_USER)):
        response = client.post("/users", json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "password123",
        })
    assert response.status_code == 201
    assert response.json()["user"]["email"] == "test@example.com"



def test_update_user_endpoint(client):
    with patch("app.services.user.update_user", new=AsyncMock(return_value=MOCK_USER)):
        response = client.patch(
            f"/users/{MOCK_USER.id}",
            json={"username": "updated"},
        )
    assert response.status_code == 200



def test_update_user_not_found(client):
    with patch("app.services.user.update_user", new=AsyncMock(return_value=None)):
        response = client.patch(
            f"/users/{uuid4()}",
            json={"username": "x"},
        )
    assert response.status_code == 404



def test_delete_user_endpoint(client):
    from main import app
    from app.services.auth import get_current_user

    mock_current_user = MagicMock()
    mock_current_user.id = MOCK_USER.id

    app.dependency_overrides[get_current_user] = lambda: mock_current_user

    with patch(
        "app.services.user.delete_user",
        new=AsyncMock(return_value=True)
    ):
        response = client.delete(f"/users/{MOCK_USER.id}")

    app.dependency_overrides.clear()

    assert response.status_code == 204


def test_delete_user_not_found(client):
    from main import app
    from app.services.auth import get_current_user

    mock_current_user = MagicMock()
    mock_current_user.id = uuid4()

    app.dependency_overrides[get_current_user] = lambda: mock_current_user

    with patch(
        "app.services.user.delete_user",
        new=AsyncMock(return_value=False),
    ):
        response = client.delete(f"/users/{uuid4()}")

    app.dependency_overrides.clear()

    assert response.status_code == 404



##test service functions

def test_password_is_hashed():
    from app.core.security import hash_password, verify_password
    plain = "mysecretpassword"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed)




async def test_create_user_calls_hash_and_repo():
    from app.services.user import create_user
    mock_session = AsyncMock()
    mock_user = MOCK_USER
    with patch("app.services.user.user_repo.create_user", new=AsyncMock(return_value=mock_user)) as mock_repo:
        with patch("app.services.user.hash_password", return_value="hashed_pw") as mock_hash:
            result = await create_user(mock_session, "test@example.com", "testuser", "plain")
    mock_hash.assert_called_once_with("plain")
    mock_repo.assert_called_once()
    assert result == mock_user


async def test_create_user_duplicate_raises_409():
    from app.services.user import create_user
    from sqlalchemy.exc import IntegrityError
    mock_session = AsyncMock()
    with patch("app.services.user.user_repo.create_user", new=AsyncMock(
        side_effect=IntegrityError(None, None, Exception())
    )):
        try:
            await create_user(mock_session, "test@example.com", "testuser", "plain")
            assert False, "Should have raised HTTPException"
        except HTTPException as e:
            assert e.status_code == 409




async def test_update_user_empty_body_raises_400():
    from app.services.user import update_user

    mock_session = AsyncMock()

    try:
        await update_user(mock_session, uuid4(), {})
        assert False, "Should have raised HTTPException"
    except HTTPException as e:
        assert e.status_code == 400
        assert e.detail == "No fields to update"



## tests for delete_user permission check

@pytest.mark.asyncio
async def test_delete_own_account_success():
    from app.services.user import delete_user

    user_id = uuid4()

    mock_session = AsyncMock()
    current_user = MagicMock()
    current_user.id = user_id

    with patch(
        "app.services.user.user_repo.delete_user",
        new=AsyncMock(return_value=True),
    ):
        result = await delete_user(mock_session, user_id, current_user)

    assert result is True


@pytest.mark.asyncio
async def test_delete_other_account_raises_403():
    from app.services.user import delete_user

    mock_session = AsyncMock()

    current_user = MagicMock()
    current_user.id = uuid4()

    with pytest.raises(HTTPException) as exc_info:
        await delete_user(
            mock_session,
            user_id=uuid4(),
            current_user=current_user,
        )

    assert exc_info.value.status_code == 403

## schema validation tests


def test_user_update_rejects_email():
    from pydantic import ValidationError
    from app.schemas.user import UserUpdateRequest

    with pytest.raises(ValidationError):
        UserUpdateRequest(username="test", email="hack@example.com")


def test_user_update_accepts_password():
    from app.schemas.user import UserUpdateRequest

    data = UserUpdateRequest(password="newpassword123")
    assert data.password == "newpassword123"