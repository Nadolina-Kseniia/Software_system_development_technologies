"""Unified error response format."""

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette import status

from booking.domain.errors import DomainError, InvalidPeriod, SeatAlreadyBooked


def error_response(code: str, message: str, http_status: int, request: Request) -> JSONResponse:
    return JSONResponse(
        status_code=http_status,
        content={
            "error": {
                "code": code,
                "message": message,
                "request_id": getattr(request.state, "request_id", None),
            }
        },
    )


async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    if isinstance(exc, SeatAlreadyBooked):
        return error_response("seat_already_booked", str(exc), status.HTTP_409_CONFLICT, request)
    if isinstance(exc, InvalidPeriod):
        return error_response(
            "validation_error", str(exc), status.HTTP_422_UNPROCESSABLE_ENTITY, request
        )
    return error_response("domain_error", str(exc), status.HTTP_400_BAD_REQUEST, request)


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, str) else "Error"
    code = "http_error"
    if isinstance(exc.detail, dict) and "code" in exc.detail:
        code = exc.detail["code"]
        detail = exc.detail.get("message", detail)
    return error_response(code, detail, exc.status_code, request)
