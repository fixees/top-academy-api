# src/top_academy_api/utils.py
from datetime import date, datetime

SENSITIVE_KEYS = {
    "password",
    "username",
    "access_token",
    "refresh_token",
    "authorization",
    "token",
    "application_key",
}


def sanitize_data(data):
    """
    Рекурсивно маскирует чувствительные поля в dict/list.
    """
    if isinstance(data, dict):
        return {
            key: ("***MASKED***" if key.lower() in SENSITIVE_KEYS else sanitize_data(value))
            for key, value in data.items()
        }
    elif isinstance(data, list):
        return [sanitize_data(item) for item in data]
    else:
        return data


def validate_date(date_str: str):
    """Проверяет формат даты YYYY-MM-DD"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"Неправильный формат даты: {date_str}. Используйте YYYY-MM-DD")


def normalize_date(value: str | datetime | date) -> str:
    """Приводит дату к YYYY-MM-DD. datetime/date форматируются, str проверяется."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, date):
        return value.isoformat()
    if not isinstance(value, str):
        raise TypeError(
            f"Дата должна быть str или datetime, получено {type(value).__name__}"
        )
    validate_date(value)
    return value
