import uuid
from collections.abc import Callable

import structlog

from booking.domain import rules
from booking.domain.errors import SeatAlreadyBooked
from booking.domain.events import BookingCreated
from booking.domain.models import Booking, BookingRequest, SeatKind, seat_kind_of
from booking.ports.clock import Clock, IdGenerator
from booking.ports.repository import BookingRepository
from booking.services.outbox import OutboxService
from booking.services.policies import BookingPolicy

PolicyFor = Callable[[SeatKind], BookingPolicy]


class BookingService:
    def __init__(
        self,
        repository: BookingRepository,
        clock: Clock,
        ids: IdGenerator,
        outbox: OutboxService,  # <--- Заменили EventBus на OutboxService
        policy_for: PolicyFor,
    ):
        self._repository = repository
        self._clock = clock
        self._ids = ids
        self._outbox = outbox
        self._policy_for = policy_for

    async def create(self, request: BookingRequest) -> Booking:
        policy = self._policy_for(seat_kind_of(request.seat_id))
        now = self._clock.now()

        rules.require_valid_period(request)
        rules.require_within_working_hours(request, policy.working_hours)
        rules.require_duration_at_most(request, policy.max_duration)
        rules.require_not_in_past(request, now)
        rules.require_advance_notice(request, now, policy.min_advance)

        conflicts = await self._repository.find_overlapping(request.seat_id, request.period)
        if conflicts:
            raise SeatAlreadyBooked(f"seat {request.seat_id} is taken")

        booking = Booking(
            id=self._ids.next_id(),
            seat_id=request.seat_id,
            user_id=request.user_id,
            period=request.period,
        )
        await self._repository.add(booking)

        # Сохраняем событие в БД (в той же транзакции)
        event = BookingCreated(
            event_id=str(uuid.uuid4()),
            booking_id=str(booking.id),
            user_id=str(booking.user_id),
            occurred_at=now,
        )
        await self._outbox.save_event(event)

        structlog.get_logger().info("booking_created", booking_id=booking.id)
        return booking
