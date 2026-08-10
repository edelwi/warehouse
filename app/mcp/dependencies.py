from typing import TypeVar
from uuid import UUID

from fastapi import HTTPException, status
from fastmcp import Context
from fastmcp.dependencies import CurrentAccessToken, Depends
from fastmcp.server.auth import AccessToken

from app.auth.current_user import CurrentUser
from app.auth.permissions import RequirePermission
from app.enums.permission_code import PermissionCode
from app.mcp.enums.mcp_state import McpState
from app.services import AuthService

T = TypeVar("T")


async def resolve(
    ctx: Context,
    service_type: type[T],
) -> T:
    container = await ctx.get_state(McpState.CONTAINER)
    return container.resolve(service_type)


def extract_bearer_token(authorization: str | None) -> str:
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    scheme, _, token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return token.strip()


# async def get_mcp_current_user(
#     ctx: Context,
# ) -> CurrentUser:
#     request = get_http_request()
#     authorization = request.headers.get("authorization")
#     token = extract_bearer_token(authorization)
#     auth_service = await resolve(ctx, AuthService)
#
#     try:
#         return await auth_service.authenticate(
#             access_token=token,
#         )
#     except ExpiredTokenError as exc:
#         raise MCPAuthenticationError(
#             detail="Access token expired",
#         ) from exc
#     except InvalidTokenError as exc:
#         raise MCPAuthenticationError(
#             detail="Invalid access token",
#         ) from exc

async def get_mcp_current_user(
    ctx: Context,
    token: AccessToken,
) -> CurrentUser:
    user_id = UUID(token.claims["sub"])

    auth_service = await resolve(ctx, AuthService)

    return await auth_service.get_current_user(
        user_id=user_id,
    )


async def require_mcp_permission(
    ctx: Context,
    token: AccessToken,
    permission: PermissionCode,
) -> CurrentUser:
    current_user = await get_mcp_current_user(
        ctx,
        token,
    )

    requirement = RequirePermission(permission)

    return await requirement(current_user)



# async def require_mcp_permission(
#     ctx: Context,
#     permission: PermissionCode,
#     current_user: CurrentUser = Depends(get_mcp_current_user),
# ) -> CurrentUser:
#
#     requirement = RequirePermission(permission)
#     return await requirement(current_user)