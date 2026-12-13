"""Application settings loaded from the environment."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

LogLevel = Literal["debug", "info", "warning", "error"]
Environment = Literal["development", "test", "production"]


class Settings(BaseSettings):
    """Runtime configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",
        case_sensitive=False,
    )

    # Базовые настройки
    port: int = Field(default=8080, ge=1, le=65535)
    log_level: LogLevel = "info"
    environment: Environment = "development"
    app_version: str = "0.0.0-dev"

    # База данных
    database_url: PostgresDsn

    # Аутентификация (Модуль 10)
    jwt_secret: SecretStr = SecretStr("dev-only-secret-change-me")
    jwt_ttl_minutes: int = 60

    # Асинхронная инфраструктура (Модуль 12)
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"
    valkey_url: str = "redis://localhost:6379/0"
    smtp_host: str = "localhost"
    smtp_port: int = 1025

    # Наблюдаемость (Модуль 14) - НОВЫЕ ПОЛЯ
    metrics_port: int = 9100
    otlp_endpoint: str = "http://localhost:4317"
    service_name: str = "booking-service"


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings, built once."""
    return Settings()  # type: ignore[call-arg]
