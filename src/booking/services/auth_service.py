"""Authentication: issue and verify JWT access tokens."""

from datetime import UTC, datetime, timedelta

import jwt
from jwt.exceptions import PyJWTError

from booking.config import Settings

_ALGORITHM = "HS256"


class InvalidToken(Exception):
    """Token is missing, malformed, expired or has wrong type."""


class AuthService:
    def __init__(self, settings: Settings) -> None:
        self._secret = settings.jwt_secret.get_secret_value()
        self._ttl_minutes = settings.jwt_ttl_minutes

    def issue(self, user_id: str, role: str) -> str:
        now = datetime.now(UTC)
        payload = {
            "sub": user_id,
            "role": role,
            "typ": "access",
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=self._ttl_minutes)).timestamp()),
        }
        return jwt.encode(payload, self._secret, algorithm=_ALGORITHM)

    def verify(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, self._secret, algorithms=[_ALGORITHM])
        except PyJWTError as error:  # <-- Заменили JWTError на PyJWTError
            raise InvalidToken(str(error)) from error
        if payload.get("typ") != "access":
            raise InvalidToken("wrong token type")
        return payload
