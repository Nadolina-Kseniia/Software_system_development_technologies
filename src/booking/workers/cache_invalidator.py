import json

import aio_pika
import redis.asyncio as redis
import structlog

logger = structlog.get_logger()


async def process_cache_invalidation(message: aio_pika.IncomingMessage, cache: redis.Redis):
    async with message.process():
        data = json.loads(message.body.decode())
        # Сбрасываем кеш списка мест
        await cache.delete("seats:list")
        logger.info("cache_invalidated", event_id=data.get("event_id"))
