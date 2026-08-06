async def test_server_info(mcp_client):
    result = await mcp_client.call_tool(
        "get_warehouse_info",
    )

    assert result.data.name == "Warehouse"
