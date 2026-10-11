"""Настройки только для ручного smoke (tests/manual/login_smoke.py)."""

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    login: SecretStr = Field(validation_alias="LOGIN")
    password: SecretStr = Field(validation_alias="PASSWORD")

    model_config = SettingsConfigDict(
        env_file="tests/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
