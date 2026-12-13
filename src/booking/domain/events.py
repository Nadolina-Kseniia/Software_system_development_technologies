"""Domain events."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class BookingCreated:
    event_id: str
    booking_id: str
    user_id: str
    occurred_at: datetime
