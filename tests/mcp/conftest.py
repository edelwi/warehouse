import typing
from contextlib import asynccontextmanager

import fastapi
import httpx
import modern_di
import pytest
from fastmcp import Client, FastMCP
from fastmcp.client.transports.http import StreamableHttpTransport

from app.mcp.lifespan import create_lifespan
from app.mcp.middleware import ModernDIMiddleware
from app.mcp.tools.products import register_product_tools
from app.settings import TestSettings

settings = TestSettings()


@pytest.fixture
async def mcp_client(
    app: fastapi.FastAPI,
    # mcp_container: modern_di.Container,
) -> typing.AsyncIterator[Client]:

    def client_factory(
        headers=None,
        timeout=None,
        auth=None,
        **kwargs,
    ) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
            headers=headers,
            timeout=timeout,
            auth=auth,
            **kwargs,
        )

    transport = StreamableHttpTransport(
        url="http://test/api/mcp",
        httpx_client_factory=client_factory,
    )

    async with Client(transport) as client:
        yield client


def make_test_mcp(
    container: modern_di.Container,
) -> FastMCP:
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
    )

    register_product_tools(mcp_server)

    return mcp_server

@asynccontextmanager
async def test_mcp_lifespan(
    server: FastMCP,
    container: modern_di.Container,
):
    async with container:
        yield {
            "container": container,
        }


# @pytest.fixture(autouse=True)
# def patch_container(monkeypatch, mcp_container):
#     monkeypatch.setattr(
#         "app.mcp.container.build_mcp_container",
#         lambda: mcp_container,
#     )

from sqlalchemy.ext import asyncio as sa

def create_mcp_test_engine() -> sa.AsyncEngine:
    return sa.create_async_engine(
        settings.db_dsn_parsed,
        echo=True,
        pool_pre_ping=True,
    )

