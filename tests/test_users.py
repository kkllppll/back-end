from unittest.mock import AsyncMock, patch
from fastapi import HTTPException
from app.models.user import User
from datetime import datetime, timezone

MOCK_USER = User(
    id=1,
    email="test@example.com",
    username="testuser",
    hashed_password="hashed",
    is_active=True,
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
)

##tests to ensure CRUD

def test_get_users(client):
    with patch("app.services.user.get_all_users", new=AsyncMock(return_value=([MOCK_USER], 1))):
        response = client.get("/users")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_get_user_by_id(client):
    with patch("app.services.user.get_user_by_id", new=AsyncMock(return_value=MOCK_USER)):
        response = client.get("/users/1")
    assert response.status_code == 200


def test_get_user_not_found(client):
    with patch("app.services.user.get_user_by_id", new=AsyncMock(return_value=None)):
        response = client.get("/users/999")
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
        response = client.patch("/users/1", json={"username": "updated"})
    assert response.status_code == 200




def test_update_user_not_found(client):
    with patch("app.services.user.update_user", new=AsyncMock(return_value=None)):
        response = client.patch("/users/999", json={"username": "x"})
    assert response.status_code == 404


def test_delete_user_endpoint(client):
    with patch("app.services.user.delete_user", new=AsyncMock(return_value=True)):
        response = client.delete("/users/1")
    assert response.status_code == 204



def test_delete_user_not_found(client):
    with patch("app.services.user.delete_user", new=AsyncMock(return_value=False)):
        response = client.delete("/users/999")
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
        await update_user(mock_session, 1, {})
        assert False, "Should have raised HTTPException"
    except HTTPException as e:
        assert e.status_code == 400
        assert e.detail == "No fields to update"