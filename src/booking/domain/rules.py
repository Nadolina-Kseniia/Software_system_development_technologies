from dataclasses import dataclass
from datetime import datetime, time, timedelta

from booking.domain.errors import (
    BookingTooLong,
    InvalidPeriod,
    OutsideWorkingHours,
)
from booking.domain.models import BookingRequest

# pragma: no mutate start
DEFAULT_MIN_DURATION = timedelta(minutes=30)


# pragma: no mutate end


@dataclass(frozen=True)
class WorkingHours:
    opens_at: time = time(8, 0)
    closes_at: time = time(22, 0)


def require_valid_period(request: BookingRequest) -> None:
    if request.period.duration < DEFAULT_MIN_DURATION:
        raise InvalidPeriod("booking is shorter than the minimum slot")  # pragma: no mutate


def require_within_working_hours(request: BookingRequest, hours: WorkingHours) -> None:
    start_time = request.period.starts_at.time()
    end_time = request.period.ends_at.time()

    if start_time < hours.opens_at or end_time > hours.closes_at:
        raise OutsideWorkingHours("outside working hours")  # pragma: no mutate


def require_duration_at_most(request: BookingRequest, max_duration: timedelta) -> None:
    if request.period.duration > max_duration:
        raise BookingTooLong(f"duration exceeds {max_duration}")  # pragma: no mutate


def require_not_in_past(request: BookingRequest, now: datetime) -> None:
    if request.period.starts_at < now:
        raise InvalidPeriod("booking starts in the past")  # pragma: no mutate


def require_advance_notice(request: BookingRequest, now: datetime, min_advance: timedelta) -> None:
    if request.period.starts_at < now + min_advance:
        raise InvalidPeriod(
            f"booking must be made at least {min_advance} in advance"
        )  # pragma: no mutate
