from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from starlette.middleware.base import BaseHTTPMiddleware

from booking.api import bookings, system
from booking.api.middleware import request_context
from booking.config import Settings, get_settings
from booking.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the application.

    Settings are an argument rather than a global so that tests can
    build the application with a configuration of their own.
    """
    settings = settings or get_settings()
    configure_logging(settings.log_level, settings.environment)

    app = FastAPI(
        title="Booking API",
        version=settings.app_version,
        docs_url="/docs",
        openapi_url="/openapi.json",
    )
    app.add_middleware(BaseHTTPMiddleware, dispatch=request_context)

    # Подключаем роутеры
    app.include_router(system.router)
    app.include_router(bookings.router)  # <--- ПОДКЛЮЧЕНИЕ

    app.dependency_overrides.setdefault(get_settings, lambda: settings)

    structlog.get_logger().info(
        "service_started",
        version=settings.app_version,
        environment=settings.environment,
        port=settings.port,
    )
    return app
