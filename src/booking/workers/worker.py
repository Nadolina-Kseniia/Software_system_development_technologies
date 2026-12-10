import asyncio

import aio_pika
import redis.asyncio as redis
import structlog

from booking.adapters.db import create_pool
from booking.adapters.valkey_processed_events import ValkeyProcessedEvents
from booking.config import get_settings
from booking.logging import configure_logging
from booking.workers.cache_invalidator import process_cache_invalidation
from booking.workers.notifier import process_notification
from booking.workers.outbox_relay import relay_outbox


async def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level, settings.environment)
    logger = structlog.get_logger()

    # 1. Connect to infrastructure
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    cache = redis.from_url(settings.valkey_url, decode_responses=True)
    events = ValkeyProcessedEvents(cache)
    pool = await create_pool(settings)

    channel = await connection.channel()
    await channel.set_qos(prefetch_count=10)

    # 2. Declare exchange
    exchange = await channel.declare_exchange(
        "booking.events", aio_pika.ExchangeType.TOPIC, durable=True
    )

    # 3. Queue for notifications (with DLQ)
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

    # 4. Queue for cache invalidation
    cache_queue = await channel.declare_queue(
        "booking.cache-invalidation", durable=True
    )
    await cache_queue.bind(exchange, routing_key="booking.*")

    # 5. Start consumers
    await notif_queue.consume(
        lambda msg: process_notification(
            msg, events, settings.smtp_host, settings.smtp_port
        )
    )
    await cache_queue.consume(lambda msg: process_cache_invalidation(msg, cache))

    # 6. Start Outbox Relay (save reference to prevent garbage collection)
    outbox_task = asyncio.create_task(relay_outbox(pool, channel))

    logger.info("worker_started")

    # Keep the task alive by awaiting it (alongside the infinite future)
    await asyncio.gather(asyncio.Future(), outbox_task)


if __name__ == "__main__":
    asyncio.run(main())
