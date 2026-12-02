"""Authentication and authorisation dependencies."""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request
from starlette import status

from booking.services.auth_service import AuthService, InvalidToken


class CurrentUser:
    def __init__(self, user_id: str, role: str) -> None:
        self.user_id = user_id
        self.role = role


def get_auth_service(request: Request) -> AuthService:
    return AuthService(request.app.state.settings)


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    auth: AuthService = Depends(get_auth_service),
) -> CurrentUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "missing_token", "message": "Authorization header missing"},
        )
    token = authorization.removeprefix("Bearer ").strip()
    try:
        payload = auth.verify(token)
    except InvalidToken as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "invalid_token", "message": str(error)},
        ) from error
    return CurrentUser(user_id=payload["sub"], role=payload["role"])


def require_admin(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "forbidden", "message": "Admin rights required"},
        )
    return user
