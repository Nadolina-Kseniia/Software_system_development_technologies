"""Audit logging service."""

import json

import asyncpg
import structlog

logger = structlog.get_logger()


class AuditService:
    def __init__(self, connection: asyncpg.Connection) -> None:
        self._connection = connection

    async def log(
        self,
        user_id: str,
        action: str,
        entity_id: str | None = None,
        details: dict | None = None,
    ) -> None:
        await self._connection.execute(
            "INSERT INTO audit_log (user_id, action, entity_id, details) VALUES ($1, $2, $3, $4)",
            user_id,
            action,
            entity_id,
            json.dumps(details) if details else None,
        )
        logger.info("audit_logged", user_id=user_id, action=action, entity_id=entity_id)
