from dotenv import load_dotenv
load_dotenv()

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    with patch("app.core.redis.redis_client.ping", new=AsyncMock(return_value=True)):
        from main import app
        with TestClient(app) as c:
            yield c