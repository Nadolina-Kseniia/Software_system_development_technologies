from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from booking.adapters.in_memory_repository import InMemoryBookingRepository
from booking.adapters.logging_notifier import LoggingNotifier
from booking.adapters.system_clock import SystemClock, UuidIdGenerator
from booking.app import create_app
from booking.config import Settings
from booking.services.booking_service import BookingService
from booking.services.factory import get_booking_service
from booking.services.policies import policy_for

TEST_DATABASE_URL = "postgresql://test:test@localhost:5432/test"

# Глобальный репозиторий для тестов, чтобы данные сохранялись между запросами
_test_repository = InMemoryBookingRepository()


@pytest.fixture
def settings() -> Settings:
    return Settings(
        environment="test",
        log_level="warning",
        app_version="0.0.0-test",
        database_url=TEST_DATABASE_URL,  # type: ignore
    )


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    app = create_app(settings=settings)

    # Подменяем зависимость для тестов, чтобы не требовать реальную БД
    def override_get_booking_service() -> BookingService:
        return BookingService(
            repository=_test_repository,
            clock=SystemClock(),
            ids=UuidIdGenerator(),
            notifier=LoggingNotifier(),
            policy_for=policy_for,
        )

    app.dependency_overrides[get_booking_service] = override_get_booking_service

    # Не используем with, чтобы не запускать lifespan (он пытается подключиться к БД)
    test_client = TestClient(app)
    yield test_client


@pytest.fixture(autouse=True)
def _clean_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)
    monkeypatch.chdir(tmp_path)
