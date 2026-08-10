import json

import pytest
from pydantic import AnyUrl


async def test_server_info(authenticated_mcp_client):
    contents = await authenticated_mcp_client.read_resource(
        "warehouse://system/info",
    )

    assert len(contents) == 1

    content = contents[0]

    assert content.uri == AnyUrl("warehouse://system/info")
    assert content.mimeType == "application/json"

    data = json.loads(content.text)

    assert data["name"] == "Warehouse"
    assert data["version"] == "0.1.0"
    assert data["features"] == [
        "inventory",
        "products",
        "stock",
        "events",
    ]

async def test_server_info_not_found(authenticated_mcp_client):
    with pytest.raises(Exception):
        await authenticated_mcp_client.read_resource(
            "warehouse://system/does-not-exist",
        )