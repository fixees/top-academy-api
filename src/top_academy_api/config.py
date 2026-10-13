# src/top_academy_api/config.py
"""Значения по умолчанию для TopAcademyClient. Можно переопределить в конструкторе."""

# Публичный application_key журнала (SPA journal.top-academy.ru), не пользовательский секрет.
APP_KEY = "6a56a5df2667e65aab73ce76d1dd737f7d1faef9c52e8b8c55ac75f565d8e8a6"

BASE_URL = "https://msapi.top-academy.ru/api/v2"
ORIGIN = "https://journal.top-academy.ru"
REFERER = "https://journal.top-academy.ru/"
USER_AGENT = "Mozilla/5.0"
ACCEPT = "application/json, text/plain, */*"
X_CACHE_CLIENT = "600"
UNAUTHORIZED_AUTHORIZATION = "Bearer null"

TIMEOUT = 15.0

# Дополнительные попытки при транспортных ошибках (итого попыток = retry_count + 1).
RETRY_COUNT = 2
RETRY_BACKOFF = 0.15

HOMEWORK_PAGE_SIZE = 10
HOMEWORK_MAX_PAGES = 10
HOMEWORK_ANSWER_MAX_LEN = 1024
