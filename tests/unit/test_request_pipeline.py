"""Конструктор клиента, ретраи, refresh, единый _request."""

from datetime import datetime

import httpx
import pytest

from top_academy_api import TopAcademyClient
from top_academy_api.exceptions import TopAcademyAuthError, TopAcademyRequestError
from tests.sample_data import AUTH_LOGIN_OK, SCHEDULE_ITEM, homework_item


@pytest.mark.asyncio
async def test_constructor_overrides_headers_and_settings():
    async with TopAcademyClient(
        base_url="https://example.test/api/v2",
        timeout=3.5,
        app_key="custom-app-key",
        origin="https://origin.test",
        referer="https://origin.test/app",
        user_agent="SDK-Test/1.0",
        x_cache_client="120",
        extra_headers={"X-Custom": "yes"},
        retry_count=0,
        retry_backoff=0,
        auto_refresh=False,
        homework_page_size=5,
        homework_max_pages=2,
        homework_answer_max_len=50,
    ) as api:
        headers = {k.lower(): v for k, v in api._client.headers.items()}
        assert str(api._client.base_url).rstrip("/") == "https://example.test/api/v2"
        assert api.timeout == 3.5
        assert api.app_key == "custom-app-key"
        assert api.retry_count == 0
        assert api.auto_refresh is False
        assert api.homework_max_pages == 2
        assert api.homework_answer_max_len == 50
        assert headers["origin"] == "https://origin.test"
        assert headers["referer"] == "https://origin.test/app"
        assert headers["user-agent"] == "SDK-Test/1.0"
        assert headers["x-cache-client"] == "120"
        assert headers["x-custom"] == "yes"


@pytest.mark.asyncio
async def test_login_uses_client_app_key(respx_mock):
    route = respx_mock.post("/auth/login").respond(200, json=AUTH_LOGIN_OK)
    async with TopAcademyClient(app_key="from-constructor") as api:
        await api.auth.login("user", "pass")
    assert b"from-constructor" in route.calls.last.request.content


@pytest.mark.asyncio
async def test_login_app_key_kwarg_overrides_constructor(respx_mock):
    route = respx_mock.post("/auth/login").respond(200, json=AUTH_LOGIN_OK)
    async with TopAcademyClient(app_key="from-constructor") as api:
        await api.auth.login("user", "pass", app_key="per-call")
    body = route.calls.last.request.content
    assert b"per-call" in body
    assert b"from-constructor" not in body


@pytest.mark.asyncio
async def test_start_and_close_without_context_manager():
    api = TopAcademyClient()
    await api.start()
    assert api._client is not None
    assert api.user is not None
    http = api._client
    await api.close()
    assert api._client is None
    assert http.is_closed


@pytest.mark.asyncio
async def test_retries_transport_error_then_succeeds(respx_mock):
    calls = {"n": 0}

    def handler(_request):
        calls["n"] += 1
        if calls["n"] < 3:
            raise httpx.ConnectError("boom")
        return httpx.Response(200, json={"ok": True})

    respx_mock.get("/flaky").mock(side_effect=handler)
    async with TopAcademyClient(retry_count=2, retry_backoff=0) as api:
        data = await api._request("GET", "/flaky")
    assert data == {"ok": True}
    assert calls["n"] == 3


@pytest.mark.asyncio
async def test_auto_refresh_on_401_then_retries(authed_client, respx_mock):
    calls = {"n": 0}

    def ping(_request):
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(401, json={"error": "expired"})
        return httpx.Response(200, json={"ok": True})

    respx_mock.get("/ping").mock(side_effect=ping)
    refresh = respx_mock.post("/auth/refresh").respond(
        200,
        json={**AUTH_LOGIN_OK, "access_token": "new-access"},
    )

    data = await authed_client._request("GET", "/ping")
    assert data == {"ok": True}
    assert refresh.called
    assert authed_client.auth.token == "new-access"
    assert authed_client._client.headers["Authorization"] == "Bearer new-access"
    assert calls["n"] == 2


@pytest.mark.asyncio
async def test_auto_refresh_disabled_raises_auth_error(respx_mock):
    respx_mock.post("/auth/login").respond(200, json=AUTH_LOGIN_OK)
    respx_mock.get("/ping").respond(401, json={"error": "expired"})
    refresh = respx_mock.post("/auth/refresh").respond(200, json=AUTH_LOGIN_OK)

    async with TopAcademyClient(auto_refresh=False) as api:
        await api.auth.login("u", "p")
        with pytest.raises(TopAcademyAuthError):
            await api._request("GET", "/ping")
    assert not refresh.called


@pytest.mark.asyncio
async def test_request_head_empty_and_non_json(client, respx_mock):
    respx_mock.head("/payment/epay/link").respond(200)
    assert await client._request("HEAD", "/payment/epay/link") == {
        "ok": True,
        "status": 200,
    }

    respx_mock.get("/no-content").respond(204)
    assert await client._request("GET", "/no-content") == {"ok": True, "status": 204}

    respx_mock.get("/html").respond(200, text="not-json")
    data = await client._request("GET", "/html")
    assert data["ok"] is True
    assert data["text"] == "not-json"


@pytest.mark.asyncio
async def test_homework_max_pages_is_configurable(authed_client, respx_mock):
    authed_client.homework_max_pages = 2
    full = [homework_item(id_=i) for i in range(10)]
    route = respx_mock.get("/homework/operations/list").respond(200, json=full)
    result = await authed_client.homework.list_homeworks()
    assert route.call_count == 2
    assert len(result) == 20


@pytest.mark.asyncio
async def test_create_homework_http_error_is_request_error(authed_client, respx_mock):
    respx_mock.post("/homework/operations/create").respond(
        400, json={"error": "bad file"}
    )
    with pytest.raises(TopAcademyRequestError) as caught:
        await authed_client.homework.create_homework(id_=1, answer_text="x")
    assert caught.value.status_code == 400
    assert "bad file" in str(caught.value)


@pytest.mark.asyncio
async def test_schedule_accepts_datetime(authed_client, respx_mock):
    route = respx_mock.get("/schedule/operations/get-by-date").respond(
        200, json=[SCHEDULE_ITEM]
    )
    day = await authed_client.schedule.get_schedule_day(datetime(2026, 3, 14, 12, 0))
    assert len(day) == 1
    assert "date_filter=2026-03-14" in str(route.calls.last.request.url)


@pytest.mark.asyncio
async def test_auth_refresh_updates_token(authed_client, respx_mock):
    respx_mock.post("/auth/refresh").respond(
        200, json={**AUTH_LOGIN_OK, "access_token": "refreshed"}
    )
    model = await authed_client.auth.refresh("refresh-token-xyz")
    assert model.access_token == "refreshed"
    assert authed_client.auth.token == "refreshed"
    assert authed_client._client.headers["Authorization"] == "Bearer refreshed"
