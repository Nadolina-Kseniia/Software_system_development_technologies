from collections.abc import AsyncIterator
from typing import Annotated

import asyncpg
from fastapi import Depends, Request

from booking.adapters.db import UnitOfWork
from booking.adapters.postgres_booking_repository import PostgresBookingRepository
from booking.adapters.system_clock import SystemClock, UuidIdGenerator
from booking.services.booking_service import BookingService
from booking.services.outbox import OutboxService
from booking.services.policies import policy_for


async def get_unit_of_work(request: Request) -> UnitOfWork:
    return UnitOfWork(request.app.state.pool)


async def get_booking_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
) -> AsyncIterator[BookingService]:
    async with uow.begin() as connection:
        yield BookingService(
            repository=PostgresBookingRepository(connection),
            clock=SystemClock(),
            ids=UuidIdGenerator(),
            outbox=OutboxService(connection),  # <--- Передаем Outbox
            policy_for=policy_for,
        )


async def get_db_connection(request: Request) -> AsyncIterator[asyncpg.Connection]:
    async with request.app.state.pool.acquire() as connection:
        yield connection
