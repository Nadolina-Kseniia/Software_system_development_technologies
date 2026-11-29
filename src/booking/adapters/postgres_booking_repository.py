"""PostgreSQL implementation of BookingRepository. Raw SQL by design."""

import asyncpg

from booking.domain.errors import SeatAlreadyBooked
from booking.domain.models import (
    Booking,
    BookingId,
    BookingStatus,
    SeatId,
    TimeRange,
    UserId,
)

_INSERT = """
    INSERT INTO bookings (id, seat_id, user_id, starts_at, ends_at, status)
    VALUES ($1, $2, $3, $4, $5, $6)
"""

_FIND_OVERLAPPING = """
    SELECT id, seat_id, user_id, starts_at, ends_at, status
      FROM bookings
     WHERE seat_id = $1
       AND status = 'active'
       AND tstzrange(starts_at, ends_at, '[)') && tstzrange($2, $3, '[)')
"""

_FIND_BY_ID = """
    SELECT id, seat_id, user_id, starts_at, ends_at, status
      FROM bookings
     WHERE id = $1
"""

_FIND_BY_USER = """
    SELECT id, seat_id, user_id, starts_at, ends_at, status
      FROM bookings
     WHERE user_id = $1
     ORDER BY starts_at DESC
     LIMIT $2
"""


class PostgresBookingRepository:
    """Implements BookingRepository over a PostgreSQL connection.

    Three responsibilities: run the query, map rows to domain objects,
    translate database errors into domain errors. No business rules.
    """

    def __init__(self, connection: asyncpg.Connection) -> None:
        self._connection = connection

    async def add(self, booking: Booking) -> None:
        try:
            await self._connection.execute(
                _INSERT,
                booking.id,
                booking.seat_id,
                booking.user_id,
                booking.period.starts_at,
                booking.period.ends_at,
                booking.status.value,
            )
        except asyncpg.exceptions.ExclusionViolationError as error:
            # База поймала гонку двух одновременных запросов
            raise SeatAlreadyBooked(f"seat {booking.seat_id} is taken") from error

    async def find_overlapping(self, seat_id: SeatId, period: TimeRange) -> list[Booking]:
        rows = await self._connection.fetch(
            _FIND_OVERLAPPING, seat_id, period.starts_at, period.ends_at
        )
        return [_to_booking(row) for row in rows]

    async def find_by_id(self, booking_id: BookingId) -> Booking | None:
        row = await self._connection.fetchrow(_FIND_BY_ID, booking_id)
        if row is None:
            return None
        return _to_booking(row)

    async def find_by_user(self, user_id: UserId, limit: int = 20) -> list[Booking]:
        rows = await self._connection.fetch(_FIND_BY_USER, user_id, limit)
        return [_to_booking(row) for row in rows]


def _to_booking(row: asyncpg.Record) -> Booking:
    """Translate a database row into a domain object."""
    return Booking(
        id=BookingId(str(row["id"])),
        seat_id=SeatId(str(row["seat_id"])),
        user_id=UserId(str(row["user_id"])),
        period=TimeRange(row["starts_at"], row["ends_at"]),
        status=BookingStatus(row["status"]),
    )
