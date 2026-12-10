"""Rate limiting middleware using Valkey (Redis)."""

import redis.asyncio as redis
import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logger = structlog.get_logger()

# Максимум 60 запросов в минуту на один IP
RATE_LIMIT = 60
WINDOW_SECONDS = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        # Пропускаем проверки для health/ready/metrics, чтобы мониторинг не блокировался
        if request.url.path in ["/health", "/ready", "/metrics"]:
            return await call_next(request)

        # Получаем IP клиента
        client_ip = request.client.host if request.client else "unknown"
        cache: redis.Redis = request.app.state.redis
        key = f"rate_limit:{client_ip}"

        try:
            # Атомарно инкрементируем и ставим TTL при первом запросе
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
            # Если кеш недоступен — не блокируем запросы (fail-open)
            logger.error("rate_limit_cache_error", error=str(e))

        return await call_next(request)
