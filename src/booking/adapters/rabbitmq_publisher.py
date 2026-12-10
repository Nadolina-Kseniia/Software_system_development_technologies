"""RabbitMQ Publisher with confirms."""

import json

import aio_pika

from booking.domain.events import BookingCreated


class RabbitMQPublisher:
    def __init__(self, channel: aio_pika.abc.AbstractChannel) -> None:
        self._channel = channel
        # Включаем publisher confirms
        self._channel.publisher_confirms = True

    async def publish_booking_created(self, event: BookingCreated) -> None:
        exchange = await self._channel.declare_exchange(
            "booking.events", aio_pika.ExchangeType.TOPIC, durable=True
        )
        message = aio_pika.Message(
            body=json.dumps(
                {
                    "event_id": event.event_id,
                    "booking_id": event.booking_id,
                    "user_id": event.user_id,
                    "occurred_at": event.occurred_at.isoformat(),
                }
            ).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )
        # Ждем подтверждения от брокера
        await exchange.publish(message, routing_key="booking.created")
