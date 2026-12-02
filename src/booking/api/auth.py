"""Authentication endpoints."""

from typing import Annotated

import asyncpg
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from booking.api.dependencies import get_db_connection
from booking.api.security import get_auth_service
from booking.services.auth_service import AuthService
from booking.services.passwords import verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "Bearer"


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    connection: Annotated[asyncpg.Connection, Depends(get_db_connection)],
    auth: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenResponse:
    row = await connection.fetchrow(
        "SELECT id, password_hash, role FROM users WHERE email = $1", payload.email
    )
    if (
        not row
        or not row["password_hash"]
        or not verify_password(payload.password, row["password_hash"])
    ):
        raise HTTPException(
            status_code=401,
            detail={"code": "invalid_credentials", "message": "Invalid email or password"},
        )
    token = auth.issue(str(row["id"]), row["role"])
    return TokenResponse(access_token=token)
