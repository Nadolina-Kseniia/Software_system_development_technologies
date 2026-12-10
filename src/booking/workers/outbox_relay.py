"""Outbox Relay Worker."""

import asyncio

import aio_pika
import asyncpg
import structlog

logger = structlog.get_logger()


async def relay_outbox(pool: asyncpg.Pool, channel: aio_pika.abc.AbstractChannel) -> None:
    """Relay events from outbox table to RabbitMQ."""
    exchange = await channel.declare_exchange(
        "booking.events", aio_pika.ExchangeType.TOPIC, durable=True
    )

    while True:
        try:
            # Combine context managers to satisfy SIM117
            async with pool.acquire() as conn, conn.transaction():
                rows = await conn.fetch("""
                    SELECT id, event_type, payload
                    FROM outbox
                    WHERE processed_at IS NULL
                    ORDER BY created_at
                    LIMIT 10
                    FOR UPDATE SKIP LOCKED
                """)

                for row in rows:
                    message = aio_pika.Message(
                        body=row["payload"].encode(),
                        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                    )
                    await exchange.publish(message, routing_key=row["event_type"])

                    await conn.execute(
                        "UPDATE outbox SET processed_at = now() WHERE id = $1", row["id"]
                    )
                    logger.info("outbox_event_relayed", event_id=str(row["id"]))

        except Exception as e:
            logger.error("outbox_relay_error", error=str(e))

        await asyncio.sleep(1)
