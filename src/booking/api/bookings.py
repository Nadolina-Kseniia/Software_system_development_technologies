"""Booking endpoints."""

import json
from datetime import datetime
from typing import Annotated

import asyncpg
from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel

from booking.api.dependencies import get_booking_service, get_db_connection
from booking.api.security import CurrentUser, get_current_user
from booking.domain.models import BookingRequest, SeatId, TimeRange, UserId
from booking.services.audit import AuditService
from booking.services.booking_service import BookingService

router = APIRouter(prefix="/bookings", tags=["bookings"])


class CreateBookingRequest(BaseModel):
    seat_id: str
    starts_at: datetime
    ends_at: datetime


class BookingResponse(BaseModel):
    id: str
    seat_id: str
    user_id: str
    starts_at: datetime
    ends_at: datetime
    status: str


@router.post("", status_code=201, response_model=BookingResponse)
async def create_booking(
    payload: CreateBookingRequest,
    user: Annotated[CurrentUser, Depends(get_current_user)],
    service: Annotated[BookingService, Depends(get_booking_service)],
    connection: Annotated[asyncpg.Connection, Depends(get_db_connection)],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> BookingResponse:
    # Idempotency check
    if idempotency_key:
        cached = await connection.fetchrow(
            "SELECT response FROM idempotency_keys WHERE key = $1", idempotency_key
        )
        if cached:
            return BookingResponse(**json.loads(cached["response"]))

    request = BookingRequest(
        seat_id=SeatId(payload.seat_id),
        user_id=UserId(user.user_id),
        period=TimeRange(payload.starts_at, payload.ends_at),
    )

    booking = await service.create(request)

    # Логируем в аудит
    audit = AuditService(connection)
    await audit.log(
        user_id=user.user_id,
        action="booking_created",
        entity_id=str(booking.id),
        details={"seat_id": str(booking.seat_id)},
    )

    response_data = BookingResponse(
        id=str(booking.id),
        seat_id=str(booking.seat_id),
        user_id=str(booking.user_id),
        starts_at=booking.period.starts_at,
        ends_at=booking.period.ends_at,
        status=booking.status.value,
    )

    if idempotency_key:
        await connection.execute(
            "INSERT INTO idempotency_keys "
            "(key, user_id, request_hash, response) "
            "VALUES ($1, $2, $3, $4)",
            idempotency_key,
            user.user_id,
            "hash",
            response_data.model_dump_json(),
        )

    return response_data
