"""Юнит-тесты utils."""

import pytest

from datetime import date, datetime

from top_academy_api.utils import normalize_date, sanitize_data, validate_date


@pytest.mark.parametrize(
    "raw,expected",
    [
        ({"password": "secret"}, {"password": "***MASKED***"}),
        ({"application_key": "abc"}, {"application_key": "***MASKED***"}),
        ({"Password": "secret"}, {"Password": "***MASKED***"}),
        ({"username": "u", "ok": 1}, {"username": "***MASKED***", "ok": 1}),
        (
            {"access_token": "a", "refresh_token": "r", "authorization": "Bearer x"},
            {
                "access_token": "***MASKED***",
                "refresh_token": "***MASKED***",
                "authorization": "***MASKED***",
            },
        ),
        (
            [{"token": "t"}, {"nested": {"password": "p"}}],
            [{"token": "***MASKED***"}, {"nested": {"password": "***MASKED***"}}],
        ),
        ("plain", "plain"),
        (42, 42),
        (None, None),
    ],
)
def test_sanitize_data(raw, expected):
    assert sanitize_data(raw) == expected


def test_validate_date_ok():
    validate_date("2026-03-14")


def test_normalize_date_str_and_datetime():
    assert normalize_date("2026-03-14") == "2026-03-14"
    assert normalize_date(datetime(2026, 3, 14, 9, 30)) == "2026-03-14"
    assert normalize_date(date(2026, 3, 14)) == "2026-03-14"


def test_normalize_date_rejects_garbage():
    with pytest.raises(TypeError):
        normalize_date(14)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", ["14.03.2026", "2026/03/14", "", "2026-13-01", "not-a-date"])
def test_validate_date_bad(bad):
    with pytest.raises(ValueError, match="Неправильный формат даты"):
        validate_date(bad)
