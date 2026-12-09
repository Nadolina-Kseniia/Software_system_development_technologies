from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from unittest.mock import AsyncMock

import asyncpg
import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from testcontainers.postgres import PostgresContainer

from booking.adapters.in_memory_repository import InMemoryBookingRepository
from booking.adapters.system_clock import SystemClock, UuidIdGenerator
from booking.api.dependencies import get_booking_service, get_db_connection, get_event_bus
from booking.api.security import CurrentUser, get_current_user
from booking.app import create_app
from booking.config import Settings
from booking.domain.events import BookingCreated
from booking.services.booking_service import BookingService
from booking.services.policies import policy_for

TEST_DATABASE_URL = "postgresql://test:test@localhost:5432/test"
ROOT = Path(__file__).resolve().parent.parent


class FakeEventBus:
    async def publish_booking_created(self, event: BookingCreated) -> None:
        pass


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
    test_repository = InMemoryBookingRepository()

    def override_get_booking_service() -> BookingService:
        return BookingService(
            repository=test_repository,
            clock=SystemClock(),
            ids=UuidIdGenerator(),
            event_bus=FakeEventBus(),  # ИСПРАВЛЕНО: event_bus вместо notifier
            policy_for=policy_for,
        )

    def override_get_current_user() -> CurrentUser:
        return CurrentUser(user_id="aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1", role="visitor")

    async def override_get_db_connection() -> AsyncIterator[AsyncMock]:
        yield AsyncMock()

    async def override_get_event_bus() -> FakeEventBus:
        return FakeEventBus()

    app.dependency_overrides[get_booking_service] = override_get_booking_service
    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[get_db_connection] = override_get_db_connection
    app.dependency_overrides[get_event_bus] = override_get_event_bus

    test_client = TestClient(app)
    yield test_client


@pytest.fixture(autouse=True)
def _clean_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)
    monkeypatch.chdir(tmp_path)


@pytest.fixture(scope="session")
def postgres_container() -> Iterator[PostgresContainer]:
    with PostgresContainer("postgres:17-alpine", driver=None) as container:
        yield container


@pytest.fixture(scope="session")
def migrated_database_url(postgres_container: PostgresContainer) -> str:
    url = postgres_container.get_connection_url()
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT / "migrations"))
    config.set_main_option("sqlalchemy.url", url)
    command.upgrade(config, "head")
    return url


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def pool(migrated_database_url: str) -> AsyncIterator[asyncpg.Pool]:
    created = await asyncpg.create_pool(migrated_database_url, min_size=1, max_size=4)
    try:
        yield created
    finally:
        await created.close()


@pytest_asyncio.fixture(loop_scope="session")
async def connection(pool: asyncpg.Pool) -> AsyncIterator[asyncpg.Connection]:
    async with pool.acquire() as conn:
        transaction = conn.transaction()
        await transaction.start()
        try:
            yield conn
        finally:
            await transaction.rollback()


@pytest_asyncio.fixture(loop_scope="session")
async def seeded(connection: asyncpg.Connection) -> asyncpg.Connection:
    await connection.execute((ROOT / "seeds" / "01_seats.sql").read_text())
    await connection.execute((ROOT / "seeds" / "02_users.sql").read_text())
    return connection
