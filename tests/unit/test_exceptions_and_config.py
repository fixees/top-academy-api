"""Исключения, конфиг, публичный экспорт пакета."""

from top_academy_api import TopAcademyClient
from top_academy_api import config
from top_academy_api.exceptions import (
    TopAcademyAuthError,
    TopAcademyError,
    TopAcademyRateLimit,
    TopAcademyRequestError,
)


def test_exception_hierarchy():
    assert issubclass(TopAcademyAuthError, TopAcademyError)
    assert issubclass(TopAcademyRateLimit, TopAcademyError)
    assert issubclass(TopAcademyRequestError, TopAcademyError)


def test_request_error_message():
    err = TopAcademyRequestError(429, "slow down")
    assert err.status_code == 429
    assert "429" in str(err)
    assert "slow down" in str(err)


def test_config_constants():
    assert config.BASE_URL.endswith("/api/v2")
    assert isinstance(config.APP_KEY, str) and len(config.APP_KEY) > 10
    assert config.TIMEOUT > 0


def test_package_exports_client():
    assert TopAcademyClient is not None
    assert TopAcademyClient.__name__ == "TopAcademyClient"
