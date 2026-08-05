from fastmcp import FastMCP

from app.mcp.lifespan import lifespan
from app.mcp.middleware import ModernDIMiddleware

mcp = FastMCP(
    name="Warehouse MCP Server",
    instructions=(
        "Provides tools for interacting with the Warehouse system. "
        "Use these tools to inspect products, inventory, stock movements, "
        "and perform warehouse operations."
    ),
    version="0.1.0",
    lifespan=lifespan,
    middleware=[ModernDIMiddleware(),],
)

from app.mcp.tools.system import register_system_tools
from app.mcp.tools.products import register_product_tools

register_system_tools(mcp)
register_product_tools(mcp)

if __name__ == "__main__":
    mcp.run()

# uv run -m playground.mcp_client