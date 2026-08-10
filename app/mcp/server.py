import modern_di
from fastmcp import FastMCP


from app.mcp.container import build_mcp_container
from app.mcp.lifespan import create_lifespan
from app.mcp.middleware import ModernDIMiddleware



def create_mcp(container: modern_di.Container,) -> FastMCP:
    from app.mcp.tools.products import register_product_tools
    from app.mcp.tools.system import register_system_tools
    from app.mcp.resources.system import register_system_resources
    from app.mcp.prompts.product import register_product_prompts
    from fastmcp.server.auth import JWTVerifier
    from app.settings import settings
    jwt_verifier = JWTVerifier(
        public_key=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        issuer=settings.jwt_issuer,
        audience=settings.jwt_audience,
    )
    mcp_server = FastMCP(
        name="Warehouse MCP Server",
        instructions=(
            "Provides tools for interacting with the Warehouse system. "
            "Use these tools to inspect products, inventory, stock movements, "
            "and perform warehouse operations."
        ),
        version="0.1.0",
        lifespan=create_lifespan(container),
        middleware=[ModernDIMiddleware()],
        auth=jwt_verifier,
    )
    register_product_tools(mcp_server)
    register_system_tools(mcp_server)
    register_system_resources(mcp_server)
    register_product_prompts(mcp_server)
    ## Register tools here
    return mcp_server

mcp = create_mcp(build_mcp_container())


if __name__ == "__main__":
    mcp.run()

# uv run -m playground.mcp_client