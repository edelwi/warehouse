import pprint
import typing
from decimal import Decimal

from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from sqlalchemy.orm import sessionmaker

from tests.factories.inventory import InventoryFactory
from tests.factories.product import ProductFactory
from tests.factories.warehouse import WarehouseFactory


async def test_receipt(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    response = await client.post(
        "/api/stock-movements/receipt",
        json={
            "warehouse_id": str(warehouse.id),
            "product_id": str(product.id),
            "quantity": "15",
            "comment": "Initial stock",
        },
        headers=admin_token,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["operation"] == "receipt"
    assert data["warehouse_id"] == str(warehouse.id)
    assert data["product_id"] == str(product.id)
    assert Decimal(data["quantity"]) == Decimal("15")


async def test_issue(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product,
        quantity=Decimal("20"),
    )

    response = await client.post(
        "/api/stock-movements/issue",
        json={
            "warehouse_id": str(warehouse.id),
            "product_id": str(product.id),
            "quantity": "5",
        },
        headers=admin_token,
    )

    assert response.status_code == 201


async def test_issue_not_enough_inventory(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    response = await client.post(
        "/api/stock-movements/issue",
        json={
            "warehouse_id": str(warehouse.id),
            "product_id": str(product.id),
            "quantity": "1",
        },
        headers=admin_token,
    )

    assert response.status_code == 400


async def test_get_stock_movement(
    client,
    admin_token,
    stock_movements_service,
    db_session: typing.AsyncIterator[AsyncSession]
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    response = await client.post(
        "/api/stock-movements/receipt",
        json={
            "warehouse_id": str(warehouse.id),
            "product_id": str(product.id),
            "quantity": "5",
        },
        headers=admin_token,
    )
    assert response.status_code == 201

    movement = response.json()

    response = await client.get(
        f"/api/stock-movements/{movement['id']}",
        headers=admin_token,
    )
    assert response.status_code == 200

    data = response.json()

    assert data["id"] == movement["id"]
    assert data["operation"] == "receipt"
    assert Decimal(data["quantity"]) == Decimal("5")

async def test_list_product_movements(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    await client.post(
        "/api/stock-movements/receipt",
        json={
            "warehouse_id": str(warehouse.id),
            "product_id": str(product.id),
            "quantity": "10",
        },
        headers=admin_token,
    )

    await client.post(
        "/api/stock-movements/issue",
        json={
            "warehouse_id": str(warehouse.id),
            "product_id": str(product.id),
            "quantity": "4",
        },
        headers=admin_token,
    )

    response = await client.get(
        f"/api/stock-movements/product/{product.id}",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 2
    assert data.get("items")

    operations = [x["operation"] for x in data["items"]]

    assert "receipt" in operations
    assert "issue" in operations


async def test_list_warehouse_movements(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    product1 = await ProductFactory.create_async()
    product2 = await ProductFactory.create_async()

    for product in (product1, product2):
        await client.post(
            "/api/stock-movements/receipt",
            json={
                "warehouse_id": str(warehouse.id),
                "product_id": str(product.id),
                "quantity": "3",
            },
            headers=admin_token,
        )

    response = await client.get(
        f"/api/stock-movements/warehouse/{warehouse.id}",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()
    assert data.get("items")
    assert data.get("total") == 2


async def test_product_movements_are_sorted_desc(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    first = await client.post(
        "/api/stock-movements/receipt",
        json={
            "warehouse_id": str(warehouse.id),
            "product_id": str(product.id),
            "quantity": "10",
        },
        headers=admin_token,
    )

    second = await client.post(
        "/api/stock-movements/issue",
        json={
            "warehouse_id": str(warehouse.id),
            "product_id": str(product.id),
            "quantity": "2",
        },
        headers=admin_token,
    )

    response = await client.get(
        f"/api/stock-movements/product/{product.id}",
        headers=admin_token,
    )

    data = response.json()

    assert data.get("items")
    assert data["items"][0]["id"] == second.json()["id"]
    assert data["items"][1]["id"] == first.json()["id"]
