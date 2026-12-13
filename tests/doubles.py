from datetime import datetime

from booking.domain.events import BookingCreated
from booking.domain.models import BookingId


class FixedClock:
    def __init__(self, moment: datetime) -> None:
        self._moment = moment

    def now(self) -> datetime:
        return self._moment


class SequentialIds:
    def __init__(self) -> None:
        self._counter = 0

    def next_id(self) -> BookingId:
        self._counter += 1
        return BookingId(f"b-{self._counter}")


class FakeOutbox:
    def __init__(self) -> None:
        self.events: list[BookingCreated] = []

    async def save_event(self, event: BookingCreated) -> None:
        self.events.append(event)
