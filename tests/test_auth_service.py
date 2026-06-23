import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.auth import AuthService
from app.schemas.auth import LoginRequest




#fixtures
@pytest.fixture
def mock_db():
    return AsyncMock()


@pytest.fixture
def auth_service(mock_db):
    return AuthService(mock_db)




##login user tests
@pytest.mark.asyncio
async def test_login_success(auth_service, mock_db):
    mock_user = MagicMock()
    mock_user.id = "test-id"
    mock_user.hashed_password = "hashed"


    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    mock_db.execute.return_value = mock_result

    with patch("app.services.auth.verify_password", return_value=True):
        with patch("app.services.auth.create_access_token", return_value="test_token"):
            data = LoginRequest(email="test@test.com", password="password")
            result = await auth_service.login(data)

    assert result.access_token == "test_token"
    assert result.token_type == "bearer"


@pytest.mark.asyncio
async def test_login_user_not_found(auth_service, mock_db):
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_db.execute.return_value = mock_result

    data = LoginRequest(email="wrong@test.com", password="password")



    with pytest.raises(ValueError):
        await auth_service.login(data)



@pytest.mark.asyncio
async def test_login_wrong_password(auth_service, mock_db):
    mock_user = MagicMock()
    mock_user.hashed_password = "hashed"

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    mock_db.execute.return_value = mock_result

    with patch("app.services.auth.verify_password", return_value=False):
        data = LoginRequest(email="test@test.com", password="wrong")
        with pytest.raises(ValueError):
            await auth_service.login(data)



@pytest.mark.asyncio
async def test_get_or_create_user_from_auth0_existing_user(auth_service, mock_db):
    mock_user = MagicMock()
    mock_user.email = "test@gmail.com"

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    mock_db.execute.return_value = mock_result

    with patch("app.services.auth.verify_auth0_token", return_value={"email": "test@gmail.com"}):
        result = await auth_service.get_or_create_user_from_auth0("fake_token")



    assert result.email == "test@gmail.com"
    mock_db.add.assert_not_called()


@pytest.mark.asyncio
async def test_get_or_create_user_from_auth0_new_user(auth_service, mock_db):
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_db.execute.return_value = mock_result
    mock_db.refresh = AsyncMock()

    with patch("app.services.auth.verify_auth0_token", return_value={"email": "new@gmail.com"}):
        await auth_service.get_or_create_user_from_auth0("fake_token")

    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()



@pytest.mark.asyncio
async def test_get_or_create_user_from_auth0_invalid_token(auth_service):
    with patch("app.services.auth.verify_auth0_token", side_effect=ValueError("invalid")):
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc:
            await auth_service.get_or_create_user_from_auth0("bad_token")
            
        assert exc.value.status_code == 401






