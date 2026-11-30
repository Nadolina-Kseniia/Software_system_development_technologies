"""Интеграционные тесты для PostgreSQL-репозитория. SQL нельзя проверить на заглушке."""

from datetime import UTC, datetime, timedelta

import pytest

from booking.adapters.postgres_booking_repository import PostgresBookingRepository
from booking.domain.errors import SeatAlreadyBooked
from booking.domain.models import (
    Booking,
    BookingId,
    BookingStatus,
    SeatId,
    TimeRange,
    UserId,
)

pytestmark = pytest.mark.asyncio(loop_scope="session")

DESK = SeatId("11111111-1111-1111-1111-111111111111")
OTHER_DESK = SeatId("11111111-1111-1111-1111-111111111112")
USER = UserId("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1")
DAY = datetime(2026, 12, 1, tzinfo=UTC)


def _booking(number: int, seat: SeatId = DESK, start_hour: int = 9, hours: int = 3) -> Booking:
    starts_at = DAY.replace(hour=start_hour)
    return Booking(
        id=BookingId(f"00000000-0000-0000-0000-00000000000{number}"),
        seat_id=seat,
        user_id=USER,
        period=TimeRange(starts_at, starts_at + timedelta(hours=hours)),
        status=BookingStatus.ACTIVE,
    )


async def test_booking_is_stored_and_read_back(seeded) -> None:
    repository = PostgresBookingRepository(seeded)
    booking = _booking(1)

    await repository.add(booking)
    found = await repository.find_by_id(booking.id)

    assert found is not None
    assert found.seat_id == DESK
    assert found.period == booking.period


async def test_overlapping_booking_is_rejected_by_the_database(seeded) -> None:
    repository = PostgresBookingRepository(seeded)
    await repository.add(_booking(1, start_hour=9, hours=3))

    with pytest.raises(SeatAlreadyBooked):
        await repository.add(_booking(2, start_hour=10, hours=1))


async def test_touching_intervals_are_allowed(seeded) -> None:
    repository = PostgresBookingRepository(seeded)
    await repository.add(_booking(1, start_hour=9, hours=3))

    await repository.add(_booking(2, start_hour=12, hours=2))

    assert len(await repository.find_by_user(USER)) == 2


async def test_other_seat_is_independent(seeded) -> None:
    repository = PostgresBookingRepository(seeded)
    await repository.add(_booking(1, seat=DESK))
    await repository.add(_booking(2, seat=OTHER_DESK))

    assert len(await repository.find_overlapping(DESK, _booking(1).period)) == 1


async def test_cancelled_booking_does_not_block_the_seat(seeded) -> None:
    repository = PostgresBookingRepository(seeded)
    await repository.add(_booking(1))
    await seeded.execute(
        "UPDATE bookings SET status = 'cancelled', cancelled_at = now() WHERE id = $1",
        _booking(1).id,
    )

    await repository.add(_booking(2))

    assert len(await repository.find_overlapping(DESK, _booking(2).period)) == 1


async def test_error_from_the_database_does_not_leak(seeded) -> None:
    repository = PostgresBookingRepository(seeded)
    await repository.add(_booking(1))

    with pytest.raises(SeatAlreadyBooked) as error:
        await repository.add(_booking(2, start_hour=10, hours=1))

    assert "asyncpg" not in type(error.value).__module__


async def test_booking_on_a_missing_seat_is_rejected(seeded) -> None:
    repository = PostgresBookingRepository(seeded)
    booking = _booking(1, seat=SeatId("99999999-9999-9999-9999-999999999999"))

    with pytest.raises(Exception):  # noqa: B017
        await repository.add(booking)


@pytest.mark.parametrize(
    ("start_hour", "hours", "conflicts"),
    [
        (9, 3, 1),
        (10, 1, 1),
        (8, 2, 1),
        (11, 3, 1),
        (7, 10, 1),
        (6, 3, 0),
        (12, 2, 0),
        (13, 1, 0),
    ],
    ids=[
        "same",
        "inside",
        "overlaps-start",
        "overlaps-end",
        "covers",
        "touches-before",
        "touches-after",
        "apart",
    ],
)
async def test_overlap_boundaries(seeded, start_hour: int, hours: int, conflicts: int) -> None:
    repository = PostgresBookingRepository(seeded)
    await repository.add(_booking(1, start_hour=9, hours=3))

    found = await repository.find_overlapping(
        DESK, _booking(9, start_hour=start_hour, hours=hours).period
    )

    assert len(found) == conflicts
