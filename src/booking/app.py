from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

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
        app.state.pool = await create_pool(settings)
        structlog.get_logger().info("database_pool_created", max_size=10)
        try:
            yield
        finally:
            await app.state.pool.close()
            structlog.get_logger().info("database_pool_closed")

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
