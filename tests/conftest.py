"""Общие фикстуры для юнит-тестов SDK (без живого API)."""

from __future__ import annotations

import pytest
import respx

from top_academy_api import TopAcademyClient
from top_academy_api.config import BASE_URL

from tests.sample_data import AUTH_LOGIN_OK


@pytest.fixture
def base_url() -> str:
    return BASE_URL


@pytest.fixture
def respx_mock():
    with respx.mock(assert_all_called=False, base_url=BASE_URL) as router:
        yield router


@pytest.fixture
async def client(respx_mock):
    """Клиент внутри async with; HTTP перехватывает respx."""
    async with TopAcademyClient() as api:
        yield api


@pytest.fixture
async def authed_client(client, respx_mock):
    """Клиент после успешного login (мок /auth/login)."""
    respx_mock.post("/auth/login").respond(200, json=AUTH_LOGIN_OK)
    await client.auth.login("user", "pass")
    return client
