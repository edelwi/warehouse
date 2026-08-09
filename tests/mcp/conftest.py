import typing
from contextlib import asynccontextmanager

import fastapi
import httpx
import modern_di
import pytest
from fastapi import FastAPI
from fastmcp import Client, FastMCP
from fastmcp.client.transports.http import StreamableHttpTransport

from app.mcp.lifespan import create_lifespan
from app.mcp.middleware import ModernDIMiddleware
from app.mcp.tools.products import register_product_tools
from app.models import User
from app.services import PasswordService, JwtService
from app.settings import TestSettings
from tests.factories.role import RoleFactory
from tests.factories.user import UserFactory

settings = TestSettings()


@pytest.fixture
async def mcp_client(
    app: fastapi.FastAPI,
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


async def create_authenticated_mcp_client(
    app: FastAPI,
    token: str,
) -> typing.AsyncIterator[Client]:

    def client_factory(
        headers=None,
        timeout=None,
        auth=None,
        **kwargs,
    ) -> httpx.AsyncClient:
        request_headers = {
            "Authorization": f"Bearer {token}",
            **(headers or {}),
        }

        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
            headers=request_headers,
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


@pytest.fixture
async def authenticated_mcp_client(
    app,
    bare_admin_token,
) -> typing.AsyncIterator[Client]:
    async for client in create_authenticated_mcp_client(
            app,
            bare_admin_token,
    ):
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


from sqlalchemy.ext import asyncio as sa

def create_mcp_test_engine() -> sa.AsyncEngine:
    return sa.create_async_engine(
        settings.db_dsn_parsed,
        echo=True,
        pool_pre_ping=True,
    )

@pytest.fixture
async def user_without_products_read(
    password_service: PasswordService,
    jwt_service: JwtService,
) -> User:
    role = await RoleFactory.create_async(
        permissions=[],
    )

    user = await UserFactory.create_async(
        roles=[role],
        is_active=True,
        password_hash=password_service.hash("secret-password"),
    )

    return user

@pytest.fixture
async def user_without_products_read_token(
    user_without_products_read: User,
    jwt_service: JwtService,
) -> str:
    token = jwt_service.create_access_token(
        user_id=user_without_products_read.id,
    )

    return token.token