# src/top_academy_api/exceptions.py


class TopAcademyError(Exception):
    """Базовая ошибка SDK"""

    def __init__(self, message: str = "", *, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class TopAcademyAuthError(TopAcademyError):
    """Ошибка авторизации"""

    def __init__(self, message: str = "You Unauthorized!", *, status_code: int | None = None):
        super().__init__(message, status_code=status_code)


class TopAcademyRateLimit(TopAcademyError):
    """Превышен лимит запросов"""

    def __init__(self, message: str = "Rate limit exceeded", *, status_code: int = 429):
        super().__init__(message, status_code=status_code)


class TopAcademyRequestError(TopAcademyError):
    """Ошибка запроса"""

    def __init__(self, status_code: int, message: str):
        super().__init__(f"{status_code}: {message}", status_code=status_code)
