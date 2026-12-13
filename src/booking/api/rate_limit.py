"""Rate limiting middleware using Valkey (Redis)."""

from typing import Any

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logger = structlog.get_logger()

RATE_LIMIT = 60
WINDOW_SECONDS = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Response:
        if request.url.path in ["/health", "/ready", "/metrics"]:
            return await call_next(request)

        # Безопасно получаем Redis из состояния приложения
        cache = getattr(request.app.state, "redis", None)
        if not cache:
            # Если Redis не настроен (например, в тестах) — пропускаем
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        key = f"rate_limit:{client_ip}"

        try:
            current = await cache.incr(key)
            if current == 1:
                await cache.expire(key, WINDOW_SECONDS)

            if current > RATE_LIMIT:
                logger.warning("rate_limit_exceeded", ip=client_ip, count=current)
                return JSONResponse(
                    status_code=429,
                    content={
                        "error": {
                            "code": "too_many_requests",
                            "message": f"Rate limit exceeded ({RATE_LIMIT} req/min)",
                        }
                    },
                )
        except Exception as e:
            logger.error("rate_limit_cache_error", error=str(e))

        return await call_next(request)
