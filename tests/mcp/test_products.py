import pytest
from fastmcp.exceptions import ToolError
from uuid6 import uuid7

from app import models
from app.services.product import ProductsService
from tests.factories.product import ProductFactory
from tests.mcp.container import build_test_mcp_container


# async def test_list_products_empty(mcp_client):
#     result = await mcp_client.call_tool(
#         "list_products",
#         {
#             "request": {
#                 "limit": 10,
#                 "offset": 0,
#             }
#         },
#     )
#
#     assert result.data.total == 0
#     assert result.data.items == []


# async def test_list_products_ok(mcp_client, mcp_container):
#     # print("TEST container", id(di_container))
#     product = await ProductFactory.create_async()
#
#     result = await mcp_client.call_tool(
#         "list_products",
#         {
#             "request": {
#                 "limit": 10,
#                 "offset": 0,
#             }
#         },
#     )
#
#     returned = [x.id for x in result.data.items]
#
#     assert str(product.id) in returned

async def test_list_products_ok(
    mcp_client,
    mcp_container,
    db_session,
):
    import sqlalchemy as sa2
    from modern_di import Scope

    # ---------------------------------------------------------
    # FACTORY
    # ---------------------------------------------------------

    product = await ProductFactory.create_async()

    print("\n========== TEST PRODUCT ==========")
    print("product.id:", product.id)

    # ---------------------------------------------------------
    # DB SESSION
    # ---------------------------------------------------------

    print("\n========== TEST DB SESSION ==========")
    print("db_session:", id(db_session))
    print("db_session.bind:", id(db_session.bind))
    print("db_session.bind type:", type(db_session.bind))
    print("db_session.in_transaction:", db_session.in_transaction())
    print(
        "db_session.bind.in_transaction:",
        db_session.bind.in_transaction(),
    )

    result = await db_session.execute(
        sa2.select(models.Product),
    )

    products = result.scalars().all()

    print("\n========== DIRECT DB RESULT ==========")
    print("products:", [str(x.id) for x in products])

    assert any(x.id == product.id for x in products), (
        f"Product {product.id} is not visible through db_session"
    )

    # ---------------------------------------------------------
    # MCP CONTAINER
    # ---------------------------------------------------------

    mcp_container = build_test_mcp_container(db_session)
    print("\n========== TEST MCP CONTAINER ==========")
    print("mcp_container:", id(mcp_container))
    async with mcp_container.build_child_container(
            scope=Scope.REQUEST,
    ) as request_container:
        products_service = request_container.resolve(
            ProductsService,
        )

        print("\n========== MCP REQUEST CONTAINER ==========")
        print("request_container:", request_container)

        products_service = request_container.resolve(
            ProductsService,
        )
        print("\n========== CONNECTION IDENTITY ==========")

        print(
            "db_session:",
            id(db_session),
        )

        print(
            "db_session.bind:",
            id(db_session.bind),
        )

        print(
            "service.session:",
            id(products_service.session),
        )

        print(
            "service.session.bind:",
            id(products_service.session.bind),
        )

        print(
            "SAME SESSION:",
            products_service.session is db_session,
        )

        print(
            "SAME BIND:",
            products_service.session.bind is db_session.bind,
        )

        print(
            "db connection:",
            db_session.bind,
        )

        print(
            "service connection:",
            products_service.session.bind,
        )
        result = await products_service.session.execute(
            sa2.select(models.Product),
        )

        print(
            "SERVICE SESSION PRODUCTS:",
            [str(x.id) for x in result.scalars().all()],
        )

        print("\n========== MCP SERVICE ==========")
        print("products_service:", products_service)
        print("service:", id(products_service))

        session = products_service.session

        print("session:", id(session))
        print("session.bind:", repr(session.bind))
        print("session.bind type:", type(session.bind))
        print("session.in_transaction:", session.in_transaction())
        print(
            "session.bind.in_transaction:",
            session.bind.in_transaction(),
        )

        rows = await products_service.list()

        print("\n========== DIRECT SERVICE RESULT ==========")
        print("rows:", [str(x.id) for x in rows])

    # ---------------------------------------------------------
    # MCP TOOL
    # ---------------------------------------------------------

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

    print("\n========== MCP TOOL RESULT ==========")
    print("returned:", returned)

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

    assert result.data.total == 5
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

    assert result.data.total == 5
    assert len(result.data.items) == 1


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

    assert result.data.total == 2
    assert len(result.data.items) == 2
    assert result.data.items[0].id == p2.id
    assert result.data.items[0].name == p2.name

    assert result.data.items[1].id == p1.id
    assert result.data.items[1].name == p1.name


async def test_get_product_ok(mcp_client):
    product = await ProductFactory.create_async()

    print(product.id)

    session = ProductFactory.__async_session__
    # await session.flush()
    # await session.commit()

    result = await mcp_client.call_tool(
        "get_product",
        {
            "request": {
                "product_id": str(product.id),
            },
        },
    )

    assert result.data.id == product.id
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
