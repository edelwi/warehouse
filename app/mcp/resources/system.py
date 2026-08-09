from fastmcp import FastMCP

from app.mcp.schemas.server_info import ServerInfo


def register_system_resources(mcp: FastMCP) -> None:

    # @mcp.tool
    # async def ping() -> str:
    #     return "pong"

    @mcp.resource(
        "warehouse://system/info",
        name="warehouse_info",
        description="General information about the Warehouse system and its capabilities.",
        mime_type="application/json",
    )
    async def warehouse_info() -> str:
        info = ServerInfo(
            name="Warehouse",
            version="0.1.0",
            features=[
                "inventory",
                "products",
                "stock",
                "events",
            ],
        )

        return info.model_dump_json()

