import pytest
from fastmcp.exceptions import ToolError
from uuid6 import uuid7

from app import models
from app.services.product import ProductsService
from tests.factories.product import ProductFactory
from tests.mcp.container import build_test_mcp_container

@pytest.mark.xfail
async def test_list_products_empty(mcp_client):
    result = await mcp_client.call_tool(
        "list_products",
        {
            "request": {
                "limit": 10,
                "offset": 0,
            }
        },
    )

    assert result.data.total == 0
    assert result.data.items == []


async def test_list_products_ok(mcp_client, mcp_container):
    product = await ProductFactory.create_async()

    result = await mcp_client.call_tool(
        "list_products",
        {
            "request": {
                "limit": 10,
                "offset": 0,
            }
        },
    )

    returned = [x.id for x in result.data.items]

    assert str(product.id) in returned

async def test_list_products_ok(
    mcp_client,
):

    product = await ProductFactory.create_async()


    result = await mcp_client.call_tool(
        "list_products",
        {
            "request": {
                "limit": 10,
                "offset": 0,
            }
        },
    )

    returned = [x.id for x in result.data.items]

    assert str(product.id) in returned

# uv run pytest -v tests/mcp/test_products.py::test_list_products_ok

async def test_list_products_limit(mcp_client):
    await ProductFactory.create_batch_async(5)

    result = await mcp_client.call_tool(
        "list_products",
        {
            "request": {
                "limit": 2,
                "offset": 0,
            }
        },
    )

    assert result.data.total >= 5
    assert len(result.data.items) == 2



async def test_list_products_offset(mcp_client):
    await ProductFactory.create_batch_async(5)

    result = await mcp_client.call_tool(
        "list_products",
        {
            "request": {
                "limit": 2,
                "offset": 4,
            }
        },
    )

    assert result.data.total >= 5
    assert len(result.data.items) >= 1


async def test_list_products_sort(mcp_client):
    p1 = await ProductFactory.create_async(name="B")
    p2 = await ProductFactory.create_async(name="A")
    result = await mcp_client.call_tool(
        "list_products",
        {
            "request": {
                "limit": 5,
                "offset": 0,
            }
        },
    )

    assert result.data.total >= 2
    assert len(result.data.items) >= 2
    assert result.data.items[0].id == str(p2.id)
    assert result.data.items[0].name == p2.name

    assert result.data.items[1].id == str(p1.id)
    assert result.data.items[1].name == p1.name


async def test_get_product_ok(mcp_client):
    product = await ProductFactory.create_async()

    result = await mcp_client.call_tool(
        "get_product",
        {
            "request": {
                "product_id": str(product.id),
            },
        },
    )

    assert result.data.id == str(product.id)
    assert result.data.name == product.name


async def test_get_product_not_found(mcp_client):
    with pytest.raises(ToolError):
        await mcp_client.call_tool(
            "get_product",
            {
                "request": {
                    "product_id": str(uuid7()),
                },
            },
        )


async def test_get_product_invalid_id(mcp_client):
    with pytest.raises(ToolError):
        await mcp_client.call_tool(
            "get_product",
            {
                "request": {
                    "product_id": "abc",
                },
            },
        )


# uv run pytest -v tests/mcp/
