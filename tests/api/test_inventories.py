from decimal import Decimal

from tests.factories.inventory import InventoryFactory
from tests.factories.product import ProductFactory
from tests.factories.warehouse import WarehouseFactory


async def test_list_inventory(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product,
        quantity=Decimal("10"),
        reserved=Decimal("2"),
    )

    response = await client.get(
        "/api/inventories/",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1


async def test_get_inventory(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    inventory = await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product,
        quantity=Decimal("10"),
        reserved=Decimal("2"),
    )

    response = await client.get(
        f"/api/inventories/{inventory.id}",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == str(inventory.id)
    assert data["warehouse"]["id"] == str(inventory.warehouse_id)
    assert data["product"]["id"] == str(inventory.product_id)


async def test_get_inventory_not_found(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    response = await client.get(
        f"/api/inventories/{warehouse.id}",
        headers=admin_token,
    )

    assert response.status_code == 404


async def test_list_inventory_by_warehouse(
    client,
    admin_token,
):
    warehouse1 = await WarehouseFactory.create_async()
    warehouse2 = await WarehouseFactory.create_async()

    product = await ProductFactory.create_async()

    await InventoryFactory.create_async(
        warehouse=warehouse1,
        product=product,
    )

    await InventoryFactory.create_async(
        warehouse=warehouse2,
        product=product,
    )

    response = await client.get(
        f"/api/inventories/by-warehouse/{warehouse1.id}",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["warehouse_id"] == str(warehouse1.id)


async def test_list_inventory_by_product(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    product1 = await ProductFactory.create_async()
    product2 = await ProductFactory.create_async()

    await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product1,
    )

    await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product2,
    )

    response = await client.get(
        f"/api/inventories/by-product/{product1.id}",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["product_id"] == str(product1.id)


async def test_get_inventory_by_product(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    inventory = await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product,
        quantity=Decimal("10"),
        reserved=Decimal("2"),
    )

    response = await client.get(
        f"/api/inventories/by-warehouse/{inventory.warehouse_id}/product/{inventory.product_id}",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == str(inventory.id)


async def test_get_inventory_by_product_not_found(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    response = await client.get(
        f"/api/inventories/by-warehouse/{warehouse.id}/product/{product.id}",
        headers=admin_token,
    )

    assert response.status_code == 404



async def test_list_inventory_in_stock(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()
    product1 = await ProductFactory.create_async()
    product2 = await ProductFactory.create_async()

    await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product1,
        quantity=Decimal("10"),
        reserved=Decimal("3"),
    )

    await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product2,
        quantity=Decimal("5"),
        reserved=Decimal("5"),
    )

    response = await client.get(
        "/api/inventories/in-stock",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1


async def test_warehouse_summary(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    await InventoryFactory.create_async(
        warehouse=warehouse,
        quantity=Decimal("10"),
        reserved=Decimal("3"),
    )

    await InventoryFactory.create_async(
        warehouse=warehouse,
        quantity=Decimal("5"),
        reserved=Decimal("1"),
    )

    response = await client.get(
        f"/api/inventories/by-warehouse/{warehouse.id}/summary",
        headers=admin_token,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["products"] == 2
    assert Decimal(data["quantity"]) == Decimal("15")
    assert Decimal(data["reserved"]) == Decimal("4")
    assert Decimal(data["available"]) == Decimal("11")


async def test_warehouse_summary_not_found(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    response = await client.get(
        f"/api/inventories/by-warehouse/{warehouse.id}/summary",
        headers=admin_token,
    )


    assert response.status_code == 200
    data = response.json()
    assert data["products"] == 0
    assert Decimal(data["quantity"]) == Decimal(0)
    assert Decimal(data["reserved"]) == Decimal(0)
    assert Decimal(data["available"]) == 0