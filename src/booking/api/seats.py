"""Seat listing endpoints."""

from typing import Annotated

import asyncpg
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from booking.adapters.seat_query import SeatQueryService
from booking.api.dependencies import get_db_connection

router = APIRouter(prefix="/seats", tags=["seats"])


class SeatResponse(BaseModel):
    id: str
    code: str
    kind: str
    capacity: int


@router.get("", response_model=list[SeatResponse])
async def list_seats(
    connection: Annotated[asyncpg.Connection, Depends(get_db_connection)],
) -> list[SeatResponse]:
    service = SeatQueryService(connection)
    seats = await service.list_active()
    return [
        SeatResponse(id=str(s["id"]), code=s["code"], kind=s["kind"], capacity=s["capacity"])
        for s in seats
    ]
