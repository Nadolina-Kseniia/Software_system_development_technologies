from dataclasses import dataclass  # pragma: no mutate
from datetime import datetime, timedelta  # pragma: no mutate
from enum import StrEnum  # pragma: no mutate
from typing import NewType  # pragma: no mutate

from booking.domain.errors import InvalidPeriod

# pragma: no mutate start
BookingId = NewType("BookingId", str)
SeatId = NewType("SeatId", str)
UserId = NewType("UserId", str)
# pragma: no mutate end


# pragma: no mutate start
class SeatKind(StrEnum):
    DESK = "desk"
    MEETING_ROOM = "meeting_room"


class BookingStatus(StrEnum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    WITHDRAWN = "withdrawn"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


# pragma: no mutate end


def seat_kind_of(seat_id: SeatId) -> SeatKind:
    return SeatKind.MEETING_ROOM if seat_id.startswith("room") else SeatKind.DESK


@dataclass(frozen=True, slots=True)  # pragma: no mutate
class TimeRange:
    """A half-open interval [starts_at, ends_at)."""

    starts_at: datetime
    ends_at: datetime

    def __post_init__(self) -> None:
        if self.ends_at <= self.starts_at:
            raise InvalidPeriod("end must be after start")

    @property
    def duration(self) -> timedelta:
        return self.ends_at - self.starts_at

    def overlaps(self, other: "TimeRange") -> bool:
        return self.starts_at < other.ends_at and other.starts_at < self.ends_at


@dataclass(frozen=True, slots=True)  # pragma: no mutate
class BookingRequest:
    seat_id: SeatId
    user_id: UserId
    period: TimeRange


@dataclass(frozen=True, slots=True)  # pragma: no mutate
class Booking:
    id: BookingId
    seat_id: SeatId
    user_id: UserId
    period: TimeRange
    status: BookingStatus = BookingStatus.ACTIVE

    def conflicts_with(self, other: "Booking") -> bool:
        return self.seat_id == other.seat_id and self.period.overlaps(other.period)
