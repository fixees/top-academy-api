from typing import TYPE_CHECKING

from .models.auth import AuthLogin

if TYPE_CHECKING:
    from .client import TopAcademyClient


class AuthManager:
    """Менеджер авторизации (удобная обёртка над AuthEndpoints)."""

    def __init__(self, client: "TopAcademyClient"):
        self._client = client

        self.model: AuthLogin | None = None
        self.token: str | None = None

    async def login(self, username: str, password: str, *, app_key: str | None = None):
        key = self._client.app_key if app_key is None else app_key
        self.model = await self._client.authmanager.login(key, username, password)
        self.token = self.model.access_token

    async def refresh(self, refresh_token: str):
        """Обновить access_token через POST /auth/refresh."""
        self.model = await self._client.authmanager.refresh(refresh_token)
        self.token = self.model.access_token
        return self.model

    async def logout(self):
        if not self.token:
            return

        await self._client.authmanager.logout()

        self.token = None
        self.model = None
        self._client.set_authorization(None)
