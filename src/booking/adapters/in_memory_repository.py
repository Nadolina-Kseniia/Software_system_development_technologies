from booking.domain.models import Booking, BookingId, SeatId, TimeRange, UserId


class InMemoryBookingRepository:
    def __init__(self) -> None:
        self._bookings: list[Booking] = []

    async def add(self, booking: Booking) -> None:
        self._bookings.append(booking)

    async def find_overlapping(self, seat_id: SeatId, period: TimeRange) -> list[Booking]:
        return [
            existing
            for existing in self._bookings
            if existing.seat_id == seat_id and existing.period.overlaps(period)
        ]

    async def find_by_id(self, booking_id: BookingId) -> Booking | None:
        for b in self._bookings:
            if b.id == booking_id:
                return b
        return None

    async def find_by_user(self, user_id: UserId, limit: int = 20) -> list[Booking]:
        user_bookings = [b for b in self._bookings if b.user_id == user_id]
        # Сортируем по времени начала (свежие сверху)
        return sorted(user_bookings, key=lambda b: b.period.starts_at, reverse=True)[:limit]
