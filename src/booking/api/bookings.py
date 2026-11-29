from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from booking.domain.errors import InvalidPeriod, SeatAlreadyBooked
from booking.domain.models import BookingRequest, SeatId, TimeRange, UserId
from booking.services.booking_service import BookingService
from booking.services.factory import get_booking_service

# Префикс задается здесь
router = APIRouter(prefix="/bookings", tags=["bookings"])


class CreateBookingRequest(BaseModel):
    seat_id: str
    user_id: str
    starts_at: datetime
    ends_at: datetime


class BookingResponse(BaseModel):
    id: str
    seat_id: str
    user_id: str
    starts_at: datetime
    ends_at: datetime


_STATUS_BY_ERROR = {
    SeatAlreadyBooked: 409,
    InvalidPeriod: 422,
}


# В декораторе указываем пустую строку, так как префикс уже есть
@router.post("", status_code=201, response_model=BookingResponse)
async def create_booking(
    payload: CreateBookingRequest,
    service: Annotated[BookingService, Depends(get_booking_service)],
) -> BookingResponse:
    try:
        request = BookingRequest(
            seat_id=SeatId(payload.seat_id),
            user_id=UserId(payload.user_id),
            period=TimeRange(payload.starts_at, payload.ends_at),
        )
        booking = await service.create(request)
    except tuple(_STATUS_BY_ERROR) as error:
        raise HTTPException(
            status_code=_STATUS_BY_ERROR[type(error)], detail=str(error)
        ) from error

    return BookingResponse(
        id=booking.id,
        seat_id=booking.seat_id,
        user_id=booking.user_id,
        starts_at=booking.period.starts_at,
        ends_at=booking.period.ends_at,
    )
