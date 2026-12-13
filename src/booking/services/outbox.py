"""Transactional outbox pattern."""

import json
import uuid

import asyncpg

from booking.domain.events import BookingCreated


class OutboxService:
    def __init__(self, connection: asyncpg.Connection) -> None:
        self._connection = connection

    async def save_event(self, event: BookingCreated) -> None:
        payload = {
            "event_id": event.event_id,
            "booking_id": event.booking_id,
            "user_id": event.user_id,
            "occurred_at": event.occurred_at.isoformat(),
        }
        await self._connection.execute(
            "INSERT INTO outbox (id, event_type, payload) VALUES ($1, $2, $3)",
            uuid.uuid4(),
            "booking.created",
            json.dumps(payload),
        )
