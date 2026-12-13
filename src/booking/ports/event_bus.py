"""Event bus interface."""

from typing import Protocol

from booking.domain.events import BookingCreated


class EventBus(Protocol):
    async def publish_booking_created(self, event: BookingCreated) -> None: ...
