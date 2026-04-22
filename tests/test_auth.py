"""Auth tests require a running PostgreSQL database and DATABASE_URL in the environment."""

import os
import uuid

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_INTEGRATION_TESTS") != "1",
    reason="Set RUN_INTEGRATION_TESTS=1 and DATABASE_URL to run",
)


@pytest.mark.asyncio
async def test_register_login_flow() -> None:
    transport = ASGITransport(app=app)
    email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/auth/register",
            json={
                "name": "Test User",
                "email": email,
                "password": "secretpass123",
            },
        )
        assert reg.status_code == 201
        login = await ac.post(
            "/auth/login",
            json={"email": email, "password": "secretpass123"},
        )
        assert login.status_code == 200
        data = login.json()
        assert "access_token" in data
        assert "refresh_token" in data
