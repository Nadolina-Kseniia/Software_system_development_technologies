from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request

from booking.adapters.db import UnitOfWork
from booking.adapters.logging_notifier import LoggingNotifier
from booking.adapters.postgres_booking_repository import PostgresBookingRepository
from booking.adapters.system_clock import SystemClock, UuidIdGenerator
from booking.services.booking_service import BookingService
from booking.services.policies import policy_for


async def get_unit_of_work(request: Request) -> UnitOfWork:
    return UnitOfWork(request.app.state.pool)


async def get_booking_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
) -> AsyncIterator[BookingService]:
    """Build the service with the real PostgreSQL repository.

    The transaction is opened here, around the whole scenario.
    """
    async with uow.begin() as connection:
        yield BookingService(
            repository=PostgresBookingRepository(connection),
            clock=SystemClock(),
            ids=UuidIdGenerator(),
            notifier=LoggingNotifier(),
            policy_for=policy_for,
        )
