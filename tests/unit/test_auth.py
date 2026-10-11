"""Тесты auth / login / logout."""

import pytest
import respx
from pydantic import ValidationError

from top_academy_api.config import APP_KEY
from top_academy_api.exceptions import TopAcademyAuthError
from top_academy_api.models.auth import AuthLogin

from tests.sample_data import AUTH_LOGIN_OK


@pytest.mark.asyncio
async def test_login_sets_token_and_authorization_header(client, respx_mock):
    route = respx_mock.post("/auth/login").respond(200, json=AUTH_LOGIN_OK)

    await client.auth.login("student", "secret")

    assert route.called
    req = route.calls.last.request
    body = req.content
    assert b"student" in body
    assert b"secret" in body
    assert APP_KEY.encode() in body

    assert client.auth.token == "access-token-abc"
    assert isinstance(client.auth.model, AuthLogin)
    assert client.auth.model.refresh_token == "refresh-token-xyz"
    assert client._client.headers["Authorization"] == "Bearer access-token-abc"


@pytest.mark.asyncio
async def test_login_http_error_becomes_auth_error(client, respx_mock):
    respx_mock.post("/auth/login").respond(401, json={"error": "bad"})
    with pytest.raises(TopAcademyAuthError):
        await client.auth.login("u", "p")
    assert client.auth.token is None


@pytest.mark.asyncio
async def test_login_invalid_payload_raises_validation_error(client, respx_mock):
    """model_validate вне try в AuthEndpoints.login — ValidationError пробрасывается как есть."""
    respx_mock.post("/auth/login").respond(200, json={"access_token": "only"})
    with pytest.raises(ValidationError):
        await client.auth.login("u", "p")


@pytest.mark.asyncio
async def test_logout_noop_without_token(client, respx_mock):
    route = respx_mock.post("/auth/logout").respond(200, json={})
    await client.auth.logout()
    assert not route.called


@pytest.mark.asyncio
async def test_logout_clears_token_keeps_header(authed_client, respx_mock):
    route = respx_mock.post("/auth/logout").respond(200, json={})
    assert authed_client.auth.token is not None

    await authed_client.auth.logout()

    assert route.called
    assert authed_client.auth.token is None
    # Текущее поведение SDK: header после logout не сбрасывается.
    assert "access-token-abc" in authed_client._client.headers["Authorization"]


@pytest.mark.asyncio
async def test_authmanager_login_updates_header_directly(client, respx_mock):
    respx_mock.post("/auth/login").respond(200, json=AUTH_LOGIN_OK)
    model = await client.authmanager.login(APP_KEY, "u", "p")
    assert model.access_token == "access-token-abc"
    assert client._client.headers["Authorization"] == "Bearer access-token-abc"
