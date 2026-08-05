from fastmcp import FastMCP

from app.mcp.schemas.server_info import ServerInfo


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
