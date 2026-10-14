from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import Mapping
from typing import Any

import httpx

from . import config
from .auth import AuthManager
from .endpoints.auth import AuthEndpoints
from .endpoints.count import CountEndpoints
from .endpoints.extra import (
    ContactsEndpoints,
    FeedbackEndpoints,
    FilesEndpoints,
    LibraryEndpoints,
    NewsEndpoints,
    PaymentEndpoints,
    PortfolioEndpoints,
    ProfileEndpoints,
    ProgressEndpoints,
    PublicEndpoints,
    ReviewsEndpoints,
    SettingsEndpoints,
    SignalEndpoints,
    StoryEndpoints,
)
from .endpoints.homework import HomeworkEndpoints
from .endpoints.metrics import MetricsEndpoints
from .endpoints.rating import RatingEndpoints
from .endpoints.schedule import ScheduleEndpoints
from .endpoints.user import UserEndpoints
from .exceptions import (
    TopAcademyAuthError,
    TopAcademyError,
    TopAcademyRateLimit,
    TopAcademyRequestError,
)
from .utils import sanitize_data

logger = logging.getLogger("top_academy_api")

_AUTH_SKIP_REFRESH_SUFFIXES = ("/auth/login", "/auth/refresh")


class TopAcademyClient:
    def __init__(
        self,
        base_url: str = config.BASE_URL,
        timeout: float = config.TIMEOUT,
        logger: logging.Logger | None = None,
        *,
        app_key: str = config.APP_KEY,
        origin: str = config.ORIGIN,
        referer: str = config.REFERER,
        user_agent: str = config.USER_AGENT,
        accept: str = config.ACCEPT,
        x_cache_client: str = config.X_CACHE_CLIENT,
        extra_headers: Mapping[str, str] | None = None,
        retry_count: int = config.RETRY_COUNT,
        retry_backoff: float = config.RETRY_BACKOFF,
        auto_refresh: bool = True,
        homework_page_size: int = config.HOMEWORK_PAGE_SIZE,
        homework_max_pages: int = config.HOMEWORK_MAX_PAGES,
        homework_answer_max_len: int = config.HOMEWORK_ANSWER_MAX_LEN,
    ):
        self.base_url = base_url
        self.timeout = timeout
        self.logger = logger
        self.app_key = app_key
        self.origin = origin
        self.referer = referer
        self.user_agent = user_agent
        self.accept = accept
        self.x_cache_client = x_cache_client
        self.extra_headers = dict(extra_headers) if extra_headers else {}
        self.retry_count = max(0, int(retry_count))
        self.retry_backoff = max(0.0, float(retry_backoff))
        self.auto_refresh = auto_refresh
        self.homework_page_size = homework_page_size
        self.homework_max_pages = homework_max_pages
        self.homework_answer_max_len = homework_answer_max_len
        self._client: httpx.AsyncClient | None = None

        # endpoints (заполняются в start() / __aenter__)
        self.auth: AuthManager
        self.authmanager: AuthEndpoints
        self.user: UserEndpoints | None = None
        self.schedule: ScheduleEndpoints | None = None
        self.metrics: MetricsEndpoints | None = None
        self.rating: RatingEndpoints | None = None
        self.homework: HomeworkEndpoints | None = None
        self.count: CountEndpoints | None = None
        self.library: LibraryEndpoints | None = None
        self.payment: PaymentEndpoints | None = None
        self.profile: ProfileEndpoints | None = None
        self.progress: ProgressEndpoints | None = None
        self.portfolio: PortfolioEndpoints | None = None
        self.settings_extra: SettingsEndpoints | None = None
        self.contacts: ContactsEndpoints | None = None
        self.reviews: ReviewsEndpoints | None = None
        self.feedback: FeedbackEndpoints | None = None
        self.news: NewsEndpoints | None = None
        self.signal: SignalEndpoints | None = None
        self.story: StoryEndpoints | None = None
        self.public: PublicEndpoints | None = None
        self.files: FilesEndpoints | None = None

    def _default_headers(self) -> dict[str, str]:
        headers = {
            "accept": self.accept,
            "origin": self.origin,
            "referer": self.referer,
            "authorization": config.UNAUTHORIZED_AUTHORIZATION,
            "x-cache-client": str(self.x_cache_client),
            "user-agent": self.user_agent,
        }
        headers.update(self.extra_headers)
        return headers

    def _wire_endpoints(self) -> None:
        self.auth = AuthManager(self)
        self.authmanager = AuthEndpoints(self)
        self.user = UserEndpoints(self)
        self.schedule = ScheduleEndpoints(self)
        self.metrics = MetricsEndpoints(self)
        self.rating = RatingEndpoints(self)
        self.homework = HomeworkEndpoints(self)
        self.count = CountEndpoints(self)
        self.library = LibraryEndpoints(self)
        self.payment = PaymentEndpoints(self)
        self.profile = ProfileEndpoints(self)
        self.progress = ProgressEndpoints(self)
        self.portfolio = PortfolioEndpoints(self)
        self.settings_extra = SettingsEndpoints(self)
        self.contacts = ContactsEndpoints(self)
        self.reviews = ReviewsEndpoints(self)
        self.feedback = FeedbackEndpoints(self)
        self.news = NewsEndpoints(self)
        self.signal = SignalEndpoints(self)
        self.story = StoryEndpoints(self)
        self.public = PublicEndpoints(self)
        self.files = FilesEndpoints(self)

    async def start(self) -> "TopAcademyClient":
        """Создаёт HTTP-сессию и эндпоинты. Вызывается из ``async with``."""
        if self._client is not None:
            return self
        # Do not set a global Content-Type: application/json — it breaks multipart
        # uploads (e.g. homework create). httpx sets it automatically for json=.
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            headers=self._default_headers(),
        )
        self._wire_endpoints()
        return self

    async def close(self) -> None:
        client = self._client
        self._client = None
        if client is not None:
            await client.aclose()

    async def __aenter__(self):
        return await self.start()

    async def __aexit__(self, exc_type, exc, tb):
        await self.close()

    def set_authorization(self, token: str | None) -> None:
        """Ставит Bearer-токен или сбрасывает заголовок в неавторизованное состояние."""
        if self._client is None:
            return
        if token:
            self._client.headers["Authorization"] = f"Bearer {token}"
        else:
            self._client.headers["Authorization"] = config.UNAUTHORIZED_AUTHORIZATION

    def _log(self) -> logging.Logger | None:
        return self.logger

    def _log_request(self, method: str, endpoint: str, params, json_, data) -> None:
        log = self._log()
        if not log:
            return
        log.debug("REQUEST %s %s", method, endpoint)
        if params:
            log.debug("Params: %s", params)
        if json_:
            log.debug("JSON: %s", sanitize_data(json_))
        if data and json_ is None:
            log.debug("Data: %s", sanitize_data(data) if isinstance(data, dict) else data)

    def _log_response(self, response: httpx.Response, data_out: Any) -> None:
        log = self._log()
        if not log:
            return
        log.debug("Status: %s", response.status_code)
        safe_response = sanitize_data(data_out)
        log.debug(
            "Response JSON:\n%s",
            json.dumps(safe_response, indent=2, ensure_ascii=False),
        )

    def _can_refresh(self) -> bool:
        auth = getattr(self, "auth", None)
        if auth is None or not getattr(auth, "model", None):
            return False
        return bool(auth.model.refresh_token)

    def _should_skip_refresh(self, endpoint: str) -> bool:
        path = endpoint.split("?", 1)[0].rstrip("/")
        return any(path.endswith(suffix) for suffix in _AUTH_SKIP_REFRESH_SUFFIXES)

    async def _try_refresh(self) -> bool:
        try:
            refresh_token = self.auth.model.refresh_token  # type: ignore[union-attr]
            await self.auth.refresh(refresh_token)
            return True
        except Exception:
            return False

    def _raise_http_error(self, response: httpx.Response) -> None:
        status = response.status_code
        message = _http_error_message(response)
        if status in (401, 403):
            raise TopAcademyAuthError("You Unauthorized!", status_code=status) from None
        if status == 429:
            raise TopAcademyRateLimit(message or "Rate limit exceeded", status_code=status)
        raise TopAcademyRequestError(status, message)

    def _parse_response(self, method: str, response: httpx.Response) -> Any:
        if method.upper() == "HEAD" or response.status_code == 204 or not response.content:
            return {"ok": True, "status": response.status_code}
        try:
            return response.json()
        except Exception:
            return {
                "ok": True,
                "status": response.status_code,
                "text": (response.text or "")[:500],
            }

    async def _request(
        self,
        method: str,
        endpoint: str,
        *,
        params=None,
        json_=None,
        data=None,
        files=None,
        headers=None,
        raise_for_status: bool = True,
        skip_auth_refresh: bool = False,
    ):
        if not self._client:
            raise TopAcademyError("Client not initialized. Use 'async with TopAcademyClient()'")

        self._log_request(method, endpoint, params, json_, data)

        skip_refresh = skip_auth_refresh or self._should_skip_refresh(endpoint)
        attempts = self.retry_count + 1
        response: httpx.Response | None = None

        for attempt in range(attempts):
            try:
                response = await self._client.request(
                    method,
                    endpoint,
                    params=params,
                    json=json_,
                    data=data,
                    files=files,
                    headers=headers,
                )
            except httpx.TransportError:
                if attempt + 1 >= attempts:
                    raise
                delay = self.retry_backoff * (attempt + 1)
                if delay:
                    await asyncio.sleep(delay)
                continue

            if (
                not skip_refresh
                and self.auto_refresh
                and response.status_code == 401
                and self._can_refresh()
            ):
                if await self._try_refresh():
                    return await self._request(
                        method,
                        endpoint,
                        params=params,
                        json_=json_,
                        data=data,
                        files=files,
                        headers=headers,
                        raise_for_status=raise_for_status,
                        skip_auth_refresh=True,
                    )

            if raise_for_status and response.is_error:
                self._raise_http_error(response)

            break

        if response is None:
            raise TopAcademyError("Empty response from API")

        data_out = self._parse_response(method, response)
        self._log_response(response, data_out)
        return data_out


def _http_error_message(response: httpx.Response) -> str:
    text = (response.text or "").strip()
    if not text:
        return response.reason_phrase or "request failed"
    try:
        payload = response.json()
    except Exception:
        return text[:500]
    if isinstance(payload, dict):
        for key in ("message", "error", "detail"):
            value = payload.get(key)
            if value:
                return str(value)[:500]
    return text[:500]
