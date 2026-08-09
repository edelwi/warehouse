import uuid

import pytest
from fastmcp.exceptions import ToolError
from uuid6 import uuid7

from tests.factories.product import ProductFactory
from tests.mcp.conftest import create_authenticated_mcp_client


# @pytest.mark.xfail
async def test_list_products_empty(authenticated_mcp_client):
    result = await authenticated_mcp_client.call_tool(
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


async def test_list_products_fail_401(mcp_client, mcp_container):
    product = await ProductFactory.create_async()

    with pytest.raises(ToolError):
        result = await mcp_client.call_tool(
            "list_products",
            {
                "request": {
                    "limit": 10,
                    "offset": 0,
                }
            },
        )


async def test_list_products_ok(
    authenticated_mcp_client,
):
    product = await ProductFactory.create_async()
    result = await authenticated_mcp_client.call_tool(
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


async def test_list_products_limit(authenticated_mcp_client):
    await ProductFactory.create_batch_async(5)

    result = await authenticated_mcp_client.call_tool(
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


async def test_list_products_offset(authenticated_mcp_client):
    await ProductFactory.create_batch_async(5)

    result = await authenticated_mcp_client.call_tool(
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


async def test_list_products_sort(authenticated_mcp_client):
    p1 = await ProductFactory.create_async(name="B")
    p2 = await ProductFactory.create_async(name="A")
    result = await authenticated_mcp_client.call_tool(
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


async def test_get_product_ok(authenticated_mcp_client):
    product = await ProductFactory.create_async()

    result = await authenticated_mcp_client.call_tool(
        "get_product",
        {
            "request": {
                "product_id": str(product.id),
            },
        },
    )

    assert result.data.id == str(product.id)
    assert result.data.name == product.name


async def test_get_product_fail_401(mcp_client):
    product = await ProductFactory.create_async()

    with pytest.raises(ToolError):
        result = await mcp_client.call_tool(
            "get_product",
            {
                "request": {
                    "product_id": str(product.id),
                },
            },
        )


async def test_get_product_not_found(authenticated_mcp_client):
    with pytest.raises(ToolError):
        await authenticated_mcp_client.call_tool(
            "get_product",
            {
                "request": {
                    "product_id": str(uuid7()),
                },
            },
        )


async def test_get_product_invalid_id(authenticated_mcp_client):
    with pytest.raises(ToolError):
        await authenticated_mcp_client.call_tool(
            "get_product",
            {
                "request": {
                    "product_id": "abc",
                },
            },
        )


@pytest.mark.asyncio
async def test_list_products_fail_403(
    app,
    jwt_service,
    just_user,
):
    token = jwt_service.create_access_token(
        user_id=just_user.id,
    )

    async for client in create_authenticated_mcp_client(
        app,
        token,
    ):
        with pytest.raises(ToolError):
            await client.call_tool(
                "list_products",
                {
                    "request": {},
                },
            )


@pytest.mark.asyncio
async def test_get_product_fail_403(
    app,
    jwt_service,
    user_without_products_read,
):
    product = await ProductFactory.create_async()

    token = jwt_service.create_access_token(
        user_id=user_without_products_read.id,
    )

    async for client in create_authenticated_mcp_client(
        app,
        token,
    ):
        with pytest.raises(ToolError):
            await client.call_tool(
                "get_product",
                {
                    "request": {
                        "product_id": str(product.id),
                    },
                },
            )


@pytest.mark.asyncio
async def test_list_products_fail_invalid_token(
    app,
    jwt_service,
):
    token = "this.is.not.a.valid.jwt"
    async for client in create_authenticated_mcp_client(
        app,
        token,
    ):
        with pytest.raises(ToolError):
            result = await client.call_tool(
                "list_products",
                {
                    "request": {},
                },
            )


@pytest.mark.asyncio
async def test_get_product_fail_invalid_token(
    app,
):
    product = await ProductFactory.create_async()

    async for client in create_authenticated_mcp_client(
        app,
        "this.is.not.a.valid.jwt",
    ):
        with pytest.raises(ToolError):
            result = await client.call_tool(
                "get_product",
                {
                    "request": {
                        "product_id": str(uuid.uuid4()),
                    },
                },
            )


# uv run pytest -v tests/mcp/
