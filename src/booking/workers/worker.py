import asyncio

import aio_pika
import redis.asyncio as redis
import structlog

from booking.adapters.valkey_processed_events import ValkeyProcessedEvents
from booking.config import get_settings
from booking.logging import configure_logging
from booking.workers.cache_invalidator import process_cache_invalidation
from booking.workers.notifier import process_notification


async def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level, settings.environment)
    logger = structlog.get_logger()

    # Connections
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    cache = redis.from_url(settings.valkey_url, decode_responses=True)
    events = ValkeyProcessedEvents(cache)

    channel = await connection.channel()
    await channel.set_qos(prefetch_count=10)

    # Declare Exchange
    exchange = await channel.declare_exchange(
        "booking.events", aio_pika.ExchangeType.TOPIC, durable=True
    )

    # Queue for notifications (with DLQ)
    await channel.declare_queue("booking.notifications.dlq", durable=True)
    notif_queue = await channel.declare_queue(
        "booking.notifications",
        durable=True,
        arguments={
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": "booking.notifications.dlq",
            "x-max-retries": 3,
        },
    )
    await notif_queue.bind(exchange, routing_key="booking.created")

    # Queue for cache
    cache_queue = await channel.declare_queue(
        "booking.cache-invalidation", durable=True
    )
    await cache_queue.bind(exchange, routing_key="booking.*")

    # Start consumers
    await notif_queue.consume(
        lambda msg: process_notification(
            msg, events, settings.smtp_host, settings.smtp_port
        )
    )
    await cache_queue.consume(lambda msg: process_cache_invalidation(msg, cache))

    logger.info("worker_started")
    await asyncio.Future()  # Run forever


if __name__ == "__main__":
    asyncio.run(main())
