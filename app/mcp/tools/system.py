from fastmcp import FastMCP, Context
from fastmcp.server.auth import AccessToken
from fastmcp.server.dependencies import CurrentAccessToken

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
    async def current_user(
        ctx: Context,
        token: AccessToken = CurrentAccessToken(),
    ) -> str:
        current_user = await get_mcp_current_user(
            ctx,
            token,
        )
        return CurrentUserResource(
            authenticated=True,
            user=CurrentUserInfo(
                id=current_user.id,
                email=current_user.email,
                permissions=[
                    permission.value for permission in current_user.permissions
                ],
            ),
        ).model_dump_json()
