from fastmcp import FastMCP, Context

from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from app.mcp.dependencies import resolve, get_mcp_current_user
from app.mcp.schemas.server_info import ServerInfo
from fastmcp.server.dependencies import get_http_request

from app.services import AuthService


def register_system_tools(mcp: FastMCP) -> None:

    @mcp.tool
    async def ping() -> str:
        return "pong"

    @mcp.tool(
        description="Returns general information about the Warehouse system and its capabilities."
    )
    async def get_warehouse_info() -> ServerInfo:
        return ServerInfo(
            name="Warehouse",
            version="0.1.0",
            features=[
                "inventory",
                "products",
                "stock",
                "events",
            ],
        )

    @mcp.tool()
    async def who_am_i(
            ctx: Context,
    ) -> dict:

        current_user = await get_mcp_current_user(ctx)

        return {
            "id": str(current_user.id),
            "email": current_user.email,
            "permissions": [
                permission.value
                for permission in current_user.permissions
            ],
        }