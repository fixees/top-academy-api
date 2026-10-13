"""Тесты TopAcademyClient / _request."""

import logging

import httpx
import pytest
import respx

from top_academy_api import TopAcademyClient
from top_academy_api.config import BASE_URL, UNAUTHORIZED_AUTHORIZATION, USER_AGENT
from top_academy_api.exceptions import (
    TopAcademyAuthError,
    TopAcademyError,
    TopAcademyRateLimit,
    TopAcademyRequestError,
)


@pytest.mark.asyncio
async def test_request_without_context_raises():
    client = TopAcademyClient()
    with pytest.raises(TopAcademyError, match="Client not initialized"):
        await client._request("GET", "/settings/user-info")


@pytest.mark.asyncio
async def test_context_wires_endpoints(client):
    assert client._client is not None
    assert client.user is not None
    assert client.homework is not None
    assert client.schedule is not None
    assert client.metrics is not None
    assert client.rating is not None
    assert client.count is not None
    assert client.authmanager is not None
    assert client.library is not None
    assert client.files is not None


@pytest.mark.asyncio
async def test_request_success_returns_json(client, respx_mock):
    respx_mock.get("/ping").respond(200, json={"ok": True})
    data = await client._request("GET", "/ping")
    assert data == {"ok": True}


@pytest.mark.asyncio
async def test_request_success_returns_list(client, respx_mock):
    respx_mock.get("/list").respond(200, json=[{"a": 1}])
    data = await client._request("GET", "/list")
    assert data == [{"a": 1}]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,exc,match",
    [
        (401, TopAcademyAuthError, "You Unauthorized!"),
        (403, TopAcademyAuthError, "You Unauthorized!"),
        (404, TopAcademyRequestError, r"404:"),
        (500, TopAcademyRequestError, r"500:"),
        (429, TopAcademyRateLimit, None),
    ],
)
async def test_request_http_errors_are_typed(client, respx_mock, status, exc, match):
    respx_mock.get("/fail").respond(status, json={"error": "x"})
    with pytest.raises(exc, match=match) as caught:
        await client._request("GET", "/fail")
    assert caught.value.status_code == status
    assert isinstance(caught.value, TopAcademyError)


@pytest.mark.asyncio
async def test_request_network_error_propagates(client, respx_mock):
    respx_mock.get("/down").mock(side_effect=httpx.ConnectError("boom"))
    with pytest.raises(httpx.ConnectError):
        await client._request("GET", "/down")


@pytest.mark.asyncio
async def test_logger_masks_sensitive_json(respx_mock, caplog):
    logger = logging.getLogger("test_ta_client")
    respx_mock.post("/auth/login").respond(200, json={"ok": True})

    with caplog.at_level(logging.DEBUG, logger="test_ta_client"):
        async with TopAcademyClient(logger=logger) as api:
            await api._request(
                "POST",
                "/auth/login",
                json_={"username": "u", "password": "secret"},
            )

    joined = "\n".join(r.message for r in caplog.records)
    assert "secret" not in joined
    assert "***MASKED***" in joined


@pytest.mark.asyncio
async def test_default_headers_on_enter(client):
    headers = {k.lower(): v for k, v in client._client.headers.items()}
    assert headers["origin"] == "https://journal.top-academy.ru"
    assert headers["authorization"] == UNAUTHORIZED_AUTHORIZATION
    assert headers["user-agent"] == USER_AGENT
    assert headers["x-cache-client"] == "600"
    assert str(client._client.base_url).rstrip("/") == BASE_URL.rstrip("/")


@pytest.mark.asyncio
async def test_aclose_on_exit():
    async with TopAcademyClient() as api:
        http = api._client
        assert not http.is_closed
    assert http.is_closed
