"""Seat listing endpoints with Cache-Aside."""

import json
from typing import Annotated

import asyncpg
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from booking.adapters.seat_query import SeatQueryService
from booking.adapters.valkey_cache import ValkeyCache
from booking.api.dependencies import get_db_connection

router = APIRouter(prefix="/seats", tags=["seats"])


class SeatResponse(BaseModel):
    id: str
    code: str
    kind: str
    capacity: int


@router.get("", response_model=list[SeatResponse])
async def list_seats(
    request: Request,
    connection: Annotated[asyncpg.Connection, Depends(get_db_connection)],
) -> list[SeatResponse]:
    cache = ValkeyCache(request.app.state.redis)
    cache_key = "seats:list"

    # 1. Try to read from cache
    cached = await cache.get(cache_key)
    if cached:
        seats_data = json.loads(cached)
        return [SeatResponse(**s) for s in seats_data]

    # 2. If miss — go to database
    service = SeatQueryService(connection)
    seats = await service.list_active()
    result = [
        SeatResponse(id=str(s["id"]), code=s["code"], kind=s["kind"], capacity=s["capacity"])
        for s in seats
    ]

    # 3. Save to cache for 5 seconds (ADR-0005)
    await cache.set(cache_key, json.dumps([r.model_dump() for r in result]), ttl_seconds=5)
    return result
