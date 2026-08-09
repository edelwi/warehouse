from fastapi import HTTPException
from fastmcp import FastMCP, Context

from app.exceptions.auth import InvalidTokenError
from app.mcp.dependencies import get_mcp_current_user
from app.mcp.schemas.server_info import CurrentUserResource, CurrentUserInfo


def register_system_tools(mcp: FastMCP) -> None:

    @mcp.tool
    async def ping() -> str:
        return "pong"

    @mcp.tool(
        name="current_user",
        description="Information about the currently authenticated Warehouse user.",
    )
    async def current_user(ctx: Context) -> str:
        try:
            user = await get_mcp_current_user(ctx)
        except (InvalidTokenError, HTTPException):  # , AttributeError
            return CurrentUserResource(
                authenticated=False,
                user=None,
            ).model_dump_json()

        return CurrentUserResource(
            authenticated=True,
            user=CurrentUserInfo(
                id=user.id,
                email=user.email,
                permissions=[permission.value for permission in user.permissions],
            ),
        ).model_dump_json()
