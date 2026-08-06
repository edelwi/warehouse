from collections.abc import AsyncIterator

import pytest

from fastmcp import Client

from app.mcp.server import mcp


@pytest.fixture
async def mcp_client() -> AsyncIterator[Client]:
    async with Client(mcp) as client:
        yield client

