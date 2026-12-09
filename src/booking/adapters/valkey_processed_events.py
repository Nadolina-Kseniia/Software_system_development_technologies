"""Idempotency via Valkey lease."""

import redis.asyncio as redis


class ValkeyProcessedEvents:
    def __init__(self, client: redis.Redis) -> None:
        self._client = client

    async def acquire_lease(self, event_id: str) -> bool:
        """Acquires a 60-second lease. Returns True if we acquired it."""
        key = f"processed:lease:{event_id}"
        # SET NX EX 60 (only if key doesn't exist, expires in 60s)
        return await self._client.set(key, "1", nx=True, ex=60)

    async def mark_processed(self, event_id: str) -> None:
        """Marks the event as processed for 24 hours."""
        await self._client.set(f"processed:done:{event_id}", "1", ex=86400)

    async def release_lease(self, event_id: str) -> None:
        """Releases the lease on failure (to allow immediate retry)."""
        await self._client.delete(f"processed:lease:{event_id}")

    async def is_processed(self, event_id: str) -> bool:
        return bool(await self._client.exists(f"processed:done:{event_id}"))
