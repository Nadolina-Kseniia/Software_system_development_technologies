import asyncio
import json
import random
from email.message import EmailMessage

import aio_pika
import aiosmtplib
import structlog

from booking.adapters.valkey_processed_events import ValkeyProcessedEvents

logger = structlog.get_logger()


def next_delay(attempt: int, base: float = 1.0, cap: float = 30.0) -> float:
    ceiling = min(cap, base * (2**attempt))
    return random.uniform(0, ceiling)


async def process_notification(
    message: aio_pika.IncomingMessage,
    events: ValkeyProcessedEvents,
    smtp_host: str,
    smtp_port: int,
) -> None:
    async with message.process(requeue=False):  # Do not automatically requeue
        data = json.loads(message.body.decode())
        event_id = data["event_id"]

        if await events.is_processed(event_id):
            logger.info("event_already_processed", event_id=event_id)
            return

        if not await events.acquire_lease(event_id):
            logger.warning("event_lease_held_by_other", event_id=event_id)
            # Wait 5 seconds (waiting for another worker to process)
            await asyncio.sleep(5)
            return

        # Simulate sending email
        try:
            msg = EmailMessage()
            msg["Subject"] = "Бронь создана"
            msg["From"] = "noreply@booking.local"
            msg["To"] = "user@example.com"
            msg.set_content(f"Бронь {data['booking_id']} создана.")

            await aiosmtplib.send(msg, hostname=smtp_host, port=smtp_port)

            await events.mark_processed(event_id)
            logger.info("notification_sent", booking_id=data["booking_id"])
        except Exception as e:
            await events.release_lease(event_id)
            logger.error("notification_failed", error=str(e), event_id=event_id)
            raise e  # Re-raise to send to DLQ or retry
