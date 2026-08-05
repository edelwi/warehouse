from typing import TypeVar

from fastmcp import Context

from app.mcp.enums.mcp_state import McpState

T = TypeVar("T")


async def resolve(
    ctx: Context,
    service_type: type[T],
) -> T:
    container = await ctx.get_state(McpState.CONTAINER)
    return container.resolve(service_type)