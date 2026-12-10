from datetime import UTC, datetime, timedelta

import pytest

from booking.adapters.in_memory_repository import InMemoryBookingRepository
from booking.domain.errors import SeatAlreadyBooked
from booking.domain.models import BookingRequest, SeatId, TimeRange, UserId
from booking.services.booking_service import BookingService
from booking.services.policies import policy_for
from tests.doubles import FakeOutbox, FixedClock, SequentialIds

NOW = datetime(2030, 10, 14, 8, 0, tzinfo=UTC)


def _request(hour: int = 9, hours: int = 3) -> BookingRequest:
    start = NOW.replace(hour=hour)
    return BookingRequest(
        SeatId("desk-1"), UserId("u-1"), TimeRange(start, start + timedelta(hours=hours))
    )


@pytest.fixture
def service():
    outbox = FakeOutbox()
    return (
        BookingService(
            repository=InMemoryBookingRepository(),
            clock=FixedClock(NOW),
            ids=SequentialIds(),
            outbox=outbox,
            policy_for=policy_for,
        ),
        outbox,
    )


async def test_booking_gets_a_generated_id(service) -> None:
    svc, _ = service
    booking = await svc.create(_request())
    assert booking.id == "b-1"


async def test_second_booking_on_the_same_seat_is_rejected(service) -> None:
    svc, _ = service
    await svc.create(_request(hour=9, hours=3))
    with pytest.raises(SeatAlreadyBooked):
        await svc.create(_request(hour=10, hours=1))


async def test_event_is_saved_to_outbox(service) -> None:
    svc, outbox = service
    booking = await svc.create(_request())

    assert len(outbox.events) == 1
    event = outbox.events[0]
    assert event.booking_id == str(booking.id)
    assert event.user_id == str(booking.user_id)
