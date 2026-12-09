from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import aio_pika
import redis.asyncio as redis
import structlog
from fastapi import FastAPI, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from booking.adapters.db import create_pool
from booking.api import auth, bookings, seats, system
from booking.api.errors import domain_error_handler, http_exception_handler
from booking.api.middleware import request_context
from booking.config import Settings, get_settings
from booking.domain.errors import DomainError
from booking.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level, settings.environment)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.settings = settings
        # БД
        app.state.pool = await create_pool(settings)
        # RabbitMQ
        app.state.rabbitmq_connection = await aio_pika.connect_robust(settings.rabbitmq_url)
        # Valkey Cache
        app.state.redis = redis.from_url(settings.valkey_url, decode_responses=True)

        structlog.get_logger().info("infrastructure_connected")
        try:
            yield
        finally:
            await app.state.pool.close()
            await app.state.rabbitmq_connection.close()
            await app.state.redis.aclose()
            structlog.get_logger().info("infrastructure_closed")

    app = FastAPI(title="Booking API", version=settings.app_version, lifespan=lifespan)
    app.add_middleware(BaseHTTPMiddleware, dispatch=request_context)

    app.add_exception_handler(DomainError, domain_error_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)

    app.include_router(system.router)
    app.include_router(auth.router)
    app.include_router(seats.router)
    app.include_router(bookings.router)

    app.dependency_overrides.setdefault(get_settings, lambda: settings)
    return app
