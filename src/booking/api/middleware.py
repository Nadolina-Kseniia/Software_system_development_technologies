"""Request-scoped logging context and metrics."""

import time
import uuid
from collections.abc import Awaitable, Callable

import structlog
from fastapi import Request, Response

from booking.observability.metrics import (
    http_request_duration_seconds,
    http_requests_total,
)

REQUEST_ID_HEADER = "X-Request-Id"


async def request_context(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Bind a request id to the logging context, log the outcome, and record metrics."""
    request_id = request.headers.get(REQUEST_ID_HEADER) or str(uuid.uuid4())
    request.state.request_id = request_id

    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(
        request_id=request_id,
        method=request.method,
        path=request.url.path,
    )

    logger = structlog.get_logger()
    started = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        logger.exception("request_failed", duration_ms=_elapsed_ms(started))
        raise

    duration = time.perf_counter() - started

    # Определяем шаблон пути (чтобы не засорять метрики ID)
    path_template = (
        request.scope.get("route", {}).path if "route" in request.scope else request.url.path
    )

    # Записываем метрики
    http_requests_total.labels(
        method=request.method,
        path=path_template,
        status=str(response.status_code),
    ).inc()

    outcome = "success" if response.status_code < 400 else "error"
    http_request_duration_seconds.labels(
        method=request.method,
        path=path_template,
        outcome=outcome,
    ).observe(duration)

    logger.info(
        "request_handled",
        status_code=response.status_code,
        duration_ms=_elapsed_ms(started),
    )
    response.headers[REQUEST_ID_HEADER] = request_id
    return response


def _elapsed_ms(started: float) -> int:
    return int((time.perf_counter() - started) * 1000)
