"""System endpoints (health, readiness)."""

import time
from typing import Literal

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel

router = APIRouter(tags=["system"])


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class ReadyCheck(BaseModel):
    status: str
    latency_ms: int | None = None
    error: str | None = None


class ReadyResponse(BaseModel):
    status: Literal["ok", "degraded", "unavailable"]
    checks: dict[str, ReadyCheck]
    version: str


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Liveness probe. Does not check external dependencies."""
    return HealthResponse()


@router.get("/ready", response_model=ReadyResponse)
async def ready(request: Request, response: Response) -> ReadyResponse:
    """Readiness probe. Checks DB, Broker, and Cache."""

    # 0. Если приложение выключается — сразу 503
    if getattr(request.app.state, "is_shutting_down", False):
        response.status_code = 503
        return ReadyResponse(
            status="unavailable",
            checks={"shutdown": ReadyCheck(status="unavailable", error="shutting down")},
            version=request.app.version,
        )

    checks = {}
    overall_status = "ok"

    # 1. DB (Essential)
    try:
        start = time.perf_counter()
        async with request.app.state.pool.acquire() as conn:
            await conn.execute("SELECT 1")
        checks["database"] = ReadyCheck(
            status="ok", latency_ms=int((time.perf_counter() - start) * 1000)
        )
    except Exception as e:
        checks["database"] = ReadyCheck(status="unavailable", error=str(e))
        overall_status = "unavailable"

    # 2. Broker (Essential)
    try:
        if (
            request.app.state.rabbitmq_connection
            and not request.app.state.rabbitmq_connection.is_closed
        ):
            checks["broker"] = ReadyCheck(status="ok")
        else:
            checks["broker"] = ReadyCheck(status="unavailable", error="connection closed")
            overall_status = "unavailable"
    except Exception as e:
        checks["broker"] = ReadyCheck(status="unavailable", error=str(e))
        overall_status = "unavailable"

    # 3. Cache (Non-essential)
    try:
        start = time.perf_counter()
        await request.app.state.redis.ping()
        checks["cache"] = ReadyCheck(
            status="ok", latency_ms=int((time.perf_counter() - start) * 1000)
        )
    except Exception as e:
        checks["cache"] = ReadyCheck(status="degraded", error=str(e))
        if overall_status == "ok":
            overall_status = "degraded"

    # 503 только если БД или Брокер недоступны
    response.status_code = 503 if overall_status == "unavailable" else 200

    return ReadyResponse(status=overall_status, checks=checks, version=request.app.version)
