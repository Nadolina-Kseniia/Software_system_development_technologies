"""Tests for TimeRange overlaps (Boundary values)."""

from datetime import UTC, datetime

import pytest

from booking.domain.models import TimeRange

BASE_START = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
BASE_END = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


@pytest.fixture
def base_range() -> TimeRange:
    return TimeRange(BASE_START, BASE_END)


@pytest.mark.parametrize(
    ("start_hour", "start_min", "end_hour", "end_min", "expected"),
    [
        (8, 0, 9, 0, False),  # touch-left [08:00, 09:00)
        (8, 0, 10, 0, True),  # overlap-left [08:00, 10:00)
        (11, 0, 13, 0, True),  # overlap-right [11:00, 13:00)
        (12, 0, 13, 0, False),  # touch-right [12:00, 13:00)
        (9, 0, 12, 0, True),  # exact [09:00, 12:00)
        (10, 0, 11, 0, True),  # inside [10:00, 11:00)
    ],
    ids=["touch-left", "overlap-left", "overlap-right", "touch-right", "exact", "inside"],
)
def test_overlaps_boundaries(
    base_range: TimeRange,
    start_hour: int,
    start_min: int,
    end_hour: int,
    end_min: int,
    expected: bool,
) -> None:
    other = TimeRange(
        datetime(2026, 12, 1, start_hour, start_min, tzinfo=UTC),
        datetime(2026, 12, 1, end_hour, end_min, tzinfo=UTC),
    )
    assert base_range.overlaps(other) is expected
