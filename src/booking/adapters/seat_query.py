"""Adapter for querying seats."""

import asyncpg


class SeatQueryService:
    def __init__(self, connection: asyncpg.Connection) -> None:
        self._connection = connection

    async def list_active(self) -> list[asyncpg.Record]:
        return await self._connection.fetch(
            "SELECT id, code, kind, capacity FROM seats WHERE is_active = true ORDER BY code"
        )
