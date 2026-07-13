import typing

import fastapi
from fastapi import status, Depends
from modern_di_fastapi import FromDI

from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from app.schemas.auth import TokenPair, LoginRequest, RefreshRequest, LogoutRequest
from app.services.auth import AuthService

ROUTER: typing.Final = fastapi.APIRouter(
    tags=["auth"],
)


@ROUTER.post(
    "/login",
    response_model=TokenPair,
)
async def login(
    request: LoginRequest,
    auth_service: AuthService = FromDI(AuthService),
):
    return await auth_service.login(request)


@ROUTER.post(
    "/refresh",
    response_model=TokenPair,
)
async def refresh(
    request: RefreshRequest,
    auth_service: AuthService = FromDI(AuthService),
):
    return await auth_service.refresh(request)


@ROUTER.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def logout(
    request: LogoutRequest,
    auth_service: AuthService = FromDI(AuthService),
) -> None:
    await auth_service.logout(request)


@ROUTER.get(
    "/me",
    response_model=CurrentUser,
)
async def me(
    current_user: CurrentUser = Depends(get_current_user),
):
    return current_user