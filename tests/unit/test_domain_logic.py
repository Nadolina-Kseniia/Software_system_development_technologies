"""Absolute comprehensive tests for domain logic to kill all mutants."""

from datetime import UTC, datetime, time, timedelta
from unittest.mock import MagicMock

import pytest

from booking.domain import rules
from booking.domain.errors import (
    BookingTooLong,
    InvalidPeriod,
    OutsideWorkingHours,
)
from booking.domain.models import (
    Booking,
    BookingId,
    BookingRequest,
    BookingStatus,
    SeatId,
    SeatKind,
    TimeRange,
    UserId,
    seat_kind_of,
)
from booking.domain.rules import WorkingHours
from booking.services.policies import policy_for

NOW = datetime(2026, 12, 1, 12, 0, 0, tzinfo=UTC)
MICRO = timedelta(microseconds=1)


# --- 1. Tests for NewType and Enum ---
def test_new_types_names() -> None:
    assert BookingId.__name__ == "BookingId"
    assert SeatId.__name__ == "SeatId"
    assert UserId.__name__ == "UserId"
    # type: ignore используется, потому что PyCharm не видит __supertype__
    assert BookingId.__supertype__ is str  # type: ignore
    assert SeatId.__supertype__ is str  # type: ignore
    assert UserId.__supertype__ is str  # type: ignore


def test_enums_exact() -> None:
    assert SeatKind.DESK == "desk"
    assert SeatKind.MEETING_ROOM == "meeting_room"
    assert BookingStatus.ACTIVE == "active"
    assert BookingStatus.CANCELLED == "cancelled"
    assert BookingStatus.WITHDRAWN == "withdrawn"
    assert BookingStatus.COMPLETED == "completed"
    assert BookingStatus.NO_SHOW == "no_show"

    assert issubclass(SeatKind, str)
    assert issubclass(BookingStatus, str)
    assert len(SeatKind) == 2
    assert len(BookingStatus) == 5


def test_seat_kind_of_exact() -> None:
    assert seat_kind_of(SeatId("room-1")) == SeatKind.MEETING_ROOM
    assert seat_kind_of(SeatId("room")) == SeatKind.MEETING_ROOM
    assert seat_kind_of(SeatId("1-room")) == SeatKind.DESK
    assert seat_kind_of(SeatId("desk-1")) == SeatKind.DESK
    assert seat_kind_of(SeatId("xyz")) == SeatKind.DESK


# --- 2. SNIPER TESTS ON DEFAULT VALUES ---
def test_working_hours_defaults() -> None:
    wh = WorkingHours()
    assert wh.opens_at == time(8, 0)
    assert wh.closes_at == time(22, 0)
    assert wh == WorkingHours(time(8, 0), time(22, 0))
    assert wh != WorkingHours(time(9, 0), time(22, 0))


def test_booking_default_status() -> None:
    b = Booking(
        id=BookingId("1"),
        seat_id=SeatId("1"),
        user_id=UserId("1"),
        period=TimeRange(NOW, NOW + timedelta(hours=1)),
    )
    assert b.status == BookingStatus.ACTIVE


# --- 3. Tests for frozen=True and slots=True ---
def test_dataclass_frozen_and_slots() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    with pytest.raises(AttributeError):
        tr.starts_at = NOW  # type: ignore
    with pytest.raises(AttributeError):
        tr.new_field = "test"  # type: ignore

    b = Booking(BookingId("1"), SeatId("1"), UserId("1"), tr, BookingStatus.ACTIVE)
    with pytest.raises(AttributeError):
        b.id = BookingId("2")  # type: ignore
    with pytest.raises(AttributeError):
        b.new_field = "test"  # type: ignore

    req = BookingRequest(SeatId("1"), UserId("1"), tr)
    with pytest.raises(AttributeError):
        req.seat_id = SeatId("2")  # type: ignore
    with pytest.raises(AttributeError):
        req.new_field = "test"  # type: ignore


# --- 4. Tests for dataclasses (__eq__, __hash__, __repr__) ---
def test_dataclass_eq_and_hash() -> None:
    tr1 = TimeRange(NOW, NOW + timedelta(hours=1))
    tr2 = TimeRange(NOW, NOW + timedelta(hours=1))
    tr3 = TimeRange(NOW, NOW + timedelta(hours=2))
    assert tr1 == tr2
    assert tr1 != tr3
    assert hash(tr1) == hash(tr2)

    b1 = Booking(BookingId("1"), SeatId("1"), UserId("1"), tr1, BookingStatus.ACTIVE)
    b2 = Booking(BookingId("1"), SeatId("1"), UserId("1"), tr1, BookingStatus.ACTIVE)
    b3 = Booking(BookingId("2"), SeatId("1"), UserId("1"), tr1, BookingStatus.ACTIVE)
    assert b1 == b2
    assert b1 != b3

    req1 = BookingRequest(SeatId("1"), UserId("1"), tr1)
    req2 = BookingRequest(SeatId("1"), UserId("1"), tr1)
    req3 = BookingRequest(SeatId("2"), UserId("1"), tr1)
    assert req1 == req2
    assert req1 != req3


def test_dataclass_eq_with_different_types() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    b = Booking(BookingId("1"), SeatId("1"), UserId("1"), tr, BookingStatus.ACTIVE)
    req = BookingRequest(SeatId("1"), UserId("1"), tr)

    assert (tr == "string") is False
    assert (b == "string") is False
    assert (req == "string") is False

    # Explicitly testing __eq__ against None to kill mutants
    assert (tr == None) is False  # noqa: E711
    assert (b == None) is False  # noqa: E711
    assert (req == None) is False  # noqa: E711


def test_booking_eq_all_fields() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    b1 = Booking(BookingId("1"), SeatId("1"), UserId("1"), tr, BookingStatus.ACTIVE)
    b2 = Booking(BookingId("2"), SeatId("1"), UserId("1"), tr, BookingStatus.ACTIVE)
    b3 = Booking(BookingId("1"), SeatId("2"), UserId("1"), tr, BookingStatus.ACTIVE)
    b4 = Booking(BookingId("1"), SeatId("1"), UserId("2"), tr, BookingStatus.ACTIVE)
    b5 = Booking(
        BookingId("1"),
        SeatId("1"),
        UserId("1"),
        TimeRange(NOW + timedelta(hours=2), NOW + timedelta(hours=3)),
        BookingStatus.ACTIVE,
    )
    b6 = Booking(BookingId("1"), SeatId("1"), UserId("1"), tr, BookingStatus.CANCELLED)
    assert b1 != b2
    assert b1 != b3
    assert b1 != b4
    assert b1 != b5
    assert b1 != b6


def test_booking_request_eq_all_fields() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    r1 = BookingRequest(SeatId("1"), UserId("1"), tr)
    r2 = BookingRequest(SeatId("2"), UserId("1"), tr)
    r3 = BookingRequest(SeatId("1"), UserId("2"), tr)
    r4 = BookingRequest(
        SeatId("1"), UserId("1"), TimeRange(NOW + timedelta(hours=2), NOW + timedelta(hours=3))
    )
    assert r1 != r2
    assert r1 != r3
    assert r1 != r4


def test_dataclass_repr() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    expected_tr = f"TimeRange(starts_at={NOW!r}, ends_at={(NOW + timedelta(hours=1))!r})"
    assert repr(tr) == expected_tr

    b = Booking(BookingId("1"), SeatId("1"), UserId("1"), tr, BookingStatus.ACTIVE)
    expected_b = (
        f"Booking(id='1', seat_id='1', user_id='1', period={tr!r}, "
        f"status=<BookingStatus.ACTIVE: 'active'>)"
    )
    assert repr(b) == expected_b

    req = BookingRequest(SeatId("1"), UserId("1"), tr)
    expected_req = f"BookingRequest(seat_id='1', user_id='1', period={tr!r})"
    assert repr(req) == expected_req


# --- 5. Tests for TimeRange ---
def test_time_range_exact() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    assert tr.starts_at == NOW
    assert tr.ends_at == NOW + timedelta(hours=1)
    assert tr.duration == timedelta(hours=1)
    assert tr.starts_at == NOW
    assert tr.ends_at == NOW + timedelta(hours=1)


def test_time_range_invalid_exact() -> None:
    with pytest.raises(InvalidPeriod) as exc:
        TimeRange(NOW, NOW)
    assert str(exc.value) == "end must be after start"

    with pytest.raises(InvalidPeriod) as exc:
        TimeRange(NOW, NOW - MICRO)
    assert str(exc.value) == "end must be after start"


def test_time_range_overlaps_exact() -> None:
    base = TimeRange(NOW, NOW + timedelta(hours=2))

    assert base.overlaps(TimeRange(NOW, NOW + timedelta(hours=2))) is True
    assert base.overlaps(TimeRange(NOW + timedelta(hours=1), NOW + timedelta(hours=2))) is True
    assert base.overlaps(TimeRange(NOW - timedelta(hours=1), NOW + MICRO)) is True
    assert (
        base.overlaps(TimeRange(NOW + timedelta(hours=2) - MICRO, NOW + timedelta(hours=3))) is True
    )

    assert base.overlaps(TimeRange(NOW - timedelta(hours=1), NOW)) is False
    assert base.overlaps(TimeRange(NOW + timedelta(hours=2), NOW + timedelta(hours=3))) is False
    assert base.overlaps(TimeRange(NOW - timedelta(hours=3), NOW - timedelta(hours=1))) is False
    assert base.overlaps(TimeRange(NOW + timedelta(hours=3), NOW + timedelta(hours=4))) is False


# --- 6. Tests for Booking.conflicts_with ---
def test_booking_conflicts_exact() -> None:
    b1 = Booking(
        id=BookingId("b-1"),
        seat_id=SeatId("desk-1"),
        user_id=UserId("u-1"),
        period=TimeRange(NOW, NOW + timedelta(hours=2)),
        status=BookingStatus.ACTIVE,
    )
    b_diff_seat = Booking(
        BookingId("2"), SeatId("desk-2"), UserId("2"), TimeRange(NOW, NOW + timedelta(hours=2))
    )
    assert b1.conflicts_with(b_diff_seat) is False

    b_no_overlap = Booking(
        BookingId("3"),
        SeatId("desk-1"),
        UserId("2"),
        TimeRange(NOW + timedelta(hours=2), NOW + timedelta(hours=3)),
    )
    assert b1.conflicts_with(b_no_overlap) is False

    b_overlap = Booking(
        BookingId("4"),
        SeatId("desk-1"),
        UserId("2"),
        TimeRange(NOW + timedelta(hours=1), NOW + timedelta(hours=3)),
    )
    assert b1.conflicts_with(b_overlap) is True


# --- 7. Tests for rules ---
@pytest.fixture
def req() -> BookingRequest:
    return BookingRequest(
        seat_id=SeatId("desk-1"),
        user_id=UserId("u-1"),
        period=TimeRange(NOW + timedelta(hours=1), NOW + timedelta(hours=2)),
    )


@pytest.fixture
def policy():
    return policy_for(SeatKind.DESK)


def test_require_valid_period_mutant_killer() -> None:
    mock_req = MagicMock()
    mock_req.period.duration = timedelta(seconds=-1)
    with pytest.raises(InvalidPeriod):
        rules.require_valid_period(mock_req)

    mock_req.period.duration = timedelta(0)
    with pytest.raises(InvalidPeriod):
        rules.require_valid_period(mock_req)

    mock_req.period.duration = timedelta(hours=1)
    rules.require_valid_period(mock_req)

    exact_req = BookingRequest(
        SeatId("1"), UserId("1"), TimeRange(NOW, NOW + timedelta(minutes=30))
    )
    rules.require_valid_period(exact_req)

    below_req = BookingRequest(
        SeatId("1"), UserId("1"), TimeRange(NOW, NOW + timedelta(minutes=30) - MICRO)
    )
    with pytest.raises(InvalidPeriod):
        rules.require_valid_period(below_req)


def test_require_within_working_hours_exact(req: BookingRequest, policy) -> None:
    opens = policy.working_hours.opens_at
    closes = policy.working_hours.closes_at

    open_time = NOW.replace(hour=opens.hour, minute=opens.minute, second=0, microsecond=0)
    close_time = NOW.replace(hour=closes.hour, minute=closes.minute, second=0, microsecond=0)

    ok_req = BookingRequest(
        req.seat_id, req.user_id, TimeRange(open_time, open_time + timedelta(hours=1))
    )
    rules.require_within_working_hours(ok_req, policy.working_hours)

    bad_req = BookingRequest(
        req.seat_id, req.user_id, TimeRange(open_time - MICRO, open_time + timedelta(hours=1))
    )
    with pytest.raises(OutsideWorkingHours) as exc:
        rules.require_within_working_hours(bad_req, policy.working_hours)
    assert str(exc.value) == "outside working hours"

    ok_req_close = BookingRequest(
        req.seat_id, req.user_id, TimeRange(close_time - timedelta(hours=1), close_time)
    )
    rules.require_within_working_hours(ok_req_close, policy.working_hours)

    bad_req_close = BookingRequest(
        req.seat_id, req.user_id, TimeRange(close_time - timedelta(hours=1), close_time + MICRO)
    )
    with pytest.raises(OutsideWorkingHours) as exc:
        rules.require_within_working_hours(bad_req_close, policy.working_hours)
    assert str(exc.value) == "outside working hours"


def test_require_duration_at_most_exact(req: BookingRequest, policy) -> None:
    ok_req = BookingRequest(req.seat_id, req.user_id, TimeRange(NOW, NOW + policy.max_duration))
    rules.require_duration_at_most(ok_req, policy.max_duration)

    bad_req = BookingRequest(
        req.seat_id, req.user_id, TimeRange(NOW, NOW + policy.max_duration + MICRO)
    )
    with pytest.raises(BookingTooLong) as exc:
        rules.require_duration_at_most(bad_req, policy.max_duration)
    assert str(exc.value) == f"duration exceeds {policy.max_duration}"


def test_require_not_in_past_exact(req: BookingRequest) -> None:
    ok_req = BookingRequest(req.seat_id, req.user_id, TimeRange(NOW, NOW + timedelta(hours=1)))
    rules.require_not_in_past(ok_req, NOW)

    bad_req = BookingRequest(
        req.seat_id, req.user_id, TimeRange(NOW - MICRO, NOW + timedelta(hours=1))
    )
    with pytest.raises(InvalidPeriod) as exc:
        rules.require_not_in_past(bad_req, NOW)
    assert str(exc.value) == "booking starts in the past"


def test_require_advance_notice_exact(req: BookingRequest, policy) -> None:
    ok_time = NOW + policy.min_advance
    ok_req = BookingRequest(
        req.seat_id, req.user_id, TimeRange(ok_time, ok_time + timedelta(hours=1))
    )
    rules.require_advance_notice(ok_req, NOW, policy.min_advance)

    bad_time = NOW + policy.min_advance - MICRO
    bad_req = BookingRequest(
        req.seat_id, req.user_id, TimeRange(bad_time, bad_time + timedelta(hours=1))
    )
    with pytest.raises(InvalidPeriod) as exc:
        rules.require_advance_notice(bad_req, NOW, policy.min_advance)
    assert str(exc.value) == f"booking must be made at least {policy.min_advance} in advance"


# --- 8. Type checking and None ---
def test_time_range_types_and_errors() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    assert type(tr.starts_at) is datetime
    assert type(tr.ends_at) is datetime
    assert type(tr.duration) is timedelta

    with pytest.raises(TypeError):
        TimeRange(None, NOW)  # type: ignore

    with pytest.raises(TypeError):
        TimeRange(NOW, None)  # type: ignore


def test_booking_request_types() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    req = BookingRequest(SeatId("1"), UserId("1"), tr)
    assert type(req.seat_id) is str
    assert type(req.user_id) is str
    assert type(req.period) is TimeRange


def test_booking_types() -> None:
    tr = TimeRange(NOW, NOW + timedelta(hours=1))
    b = Booking(BookingId("1"), SeatId("1"), UserId("1"), tr, BookingStatus.ACTIVE)
    assert type(b.id) is str
    assert type(b.seat_id) is str
    assert type(b.user_id) is str
    assert type(b.period) is TimeRange
    assert type(b.status) is BookingStatus


def test_rules_with_none() -> None:
    with pytest.raises(AttributeError):
        rules.require_valid_period(None)  # type: ignore
    with pytest.raises(AttributeError):
        rules.require_within_working_hours(None, None)  # type: ignore
    with pytest.raises(AttributeError):
        rules.require_duration_at_most(None, None)  # type: ignore
    with pytest.raises(AttributeError):
        rules.require_not_in_past(None, None)  # type: ignore
    with pytest.raises(AttributeError):
        rules.require_advance_notice(None, None, None)  # type: ignore


def test_conflicts_with_none() -> None:
    b1 = Booking(BookingId("1"), SeatId("1"), UserId("1"), TimeRange(NOW, NOW + timedelta(hours=1)))
    with pytest.raises(AttributeError):
        b1.conflicts_with(None)  # type: ignore
