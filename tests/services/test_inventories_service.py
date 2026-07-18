from decimal import Decimal

import pytest

from app.exceptions.common import InventoryNotFound
from app.exceptions.stock import InsufficientInventory
from tests.factories.inventory import InventoryFactory
from tests.factories.product import ProductFactory
from tests.factories.warehouse import WarehouseFactory


async def test_require_with_details(
    inventories_service,
):
    inventory = await InventoryFactory.create_async()

    result = await inventories_service.require_with_details(
        inventory_id=inventory.id,
    )

    assert result.id == inventory.id
    assert result.product is not None
    assert result.warehouse is not None

    assert result.product.id == inventory.product_id
    assert result.warehouse.id == inventory.warehouse_id


async def test_require_with_details_not_found(
    inventories_service,
):
    warehouse = await WarehouseFactory.create_async()

    with pytest.raises(InventoryNotFound):
        await inventories_service.require_with_details(
            inventory_id=warehouse.id,
        )

async def test_require_by_product_with_details(
    inventories_service,
):
    wh = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    inventory = await InventoryFactory.create_async(
        warehouse_id=wh.id,
        product_id=product.id,
    )

    result = await inventories_service.require_by_product_with_details(
        warehouse_id=inventory.warehouse_id,
        product_id=inventory.product_id,
    )

    assert result.id == inventory.id
    assert result.product.id == inventory.product_id
    assert result.warehouse.id == inventory.warehouse_id


async def test_require_by_product_with_details_not_found(
    inventories_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    with pytest.raises(InventoryNotFound):
        await inventories_service.require_by_product_with_details(
            warehouse_id=warehouse.id,
            product_id=product.id,
        )

async def test_get_or_create_existing(
    inventories_service,
):
    inventory = await InventoryFactory.create_async()

    result = await inventories_service.get_or_create(
        warehouse_id=inventory.warehouse_id,
        product_id=inventory.product_id,
    )

    assert result.id == inventory.id


async def test_get_or_create_new(
    inventories_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    result = await inventories_service.get_or_create(
        warehouse_id=warehouse.id,
        product_id=product.id,
    )

    assert result.warehouse_id == warehouse.id
    assert result.product_id == product.id
    assert result.quantity == Decimal("0")
    assert result.reserved == Decimal("0")


async def test_increase_existing_inventory(
    inventories_service,
):
    inventory = await InventoryFactory.create_async(
        quantity=Decimal("10"),
    )

    result = await inventories_service.increase(
        warehouse_id=inventory.warehouse_id,
        product_id=inventory.product_id,
        quantity=Decimal("5"),
    )

    assert result.quantity == Decimal("15")


async def test_increase_creates_inventory(
    inventories_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    result = await inventories_service.increase(
        warehouse_id=warehouse.id,
        product_id=product.id,
        quantity=Decimal("5"),
    )

    assert result.warehouse_id == warehouse.id
    assert result.product_id == product.id
    assert result.quantity == Decimal("5")
    assert result.reserved == Decimal("0")

async def test_increase_zero_quantity(
    inventories_service,
):
    inventory = await InventoryFactory.create_async()

    with pytest.raises(ValueError):
        await inventories_service.increase(
            warehouse_id=inventory.warehouse_id,
            product_id=inventory.product_id,
            quantity=Decimal("0"),
        )

async def test_increase_negative_quantity(
    inventories_service,
):
    inventory = await InventoryFactory.create_async()

    with pytest.raises(ValueError):
        await inventories_service.increase(
            warehouse_id=inventory.warehouse_id,
            product_id=inventory.product_id,
            quantity=Decimal("-5"),
        )


async def test_decrease(
    inventories_service,
):
    inventory = await InventoryFactory.create_async(
        quantity=Decimal("10"),
    )

    result = await inventories_service.decrease(
        warehouse_id=inventory.warehouse_id,
        product_id=inventory.product_id,
        quantity=Decimal("4"),
    )

    assert result.quantity == Decimal("6")


async def test_decrease_not_found(
    inventories_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()

    with pytest.raises(InsufficientInventory):
        await inventories_service.decrease(
            warehouse_id=warehouse.id,
            product_id=product.id,
            quantity=Decimal("1"),
        )


async def test_decrease_not_enough(
    inventories_service,
):
    inventory = await InventoryFactory.create_async(
        quantity=Decimal("10"),
        reserved=Decimal("3"),
    )

    with pytest.raises(InsufficientInventory):
        await inventories_service.decrease(
            warehouse_id=inventory.warehouse_id,
            product_id=inventory.product_id,
            quantity=Decimal("8"),
        )

async def test_decrease_zero_quantity(
    inventories_service,
):
    inventory = await InventoryFactory.create_async()

    with pytest.raises(ValueError):
        await inventories_service.decrease(
            warehouse_id=inventory.warehouse_id,
            product_id=inventory.product_id,
            quantity=Decimal("0"),
        )

async def test_decrease_negative_quantity(
    inventories_service,
):
    inventory = await InventoryFactory.create_async()

    with pytest.raises(ValueError):
        await inventories_service.decrease(
            warehouse_id=inventory.warehouse_id,
            product_id=inventory.product_id,
            quantity=Decimal("-1"),
        )

async def test_decrease_uses_available_quantity(
    inventories_service,
):
    inventory = await InventoryFactory.create_async(
        quantity=Decimal("10"),
        reserved=Decimal("9"),
    )

    with pytest.raises(InsufficientInventory):
        await inventories_service.decrease(
            warehouse_id=inventory.warehouse_id,
            product_id=inventory.product_id,
            quantity=Decimal("2"),
        )


async def test_list_inventory(
    inventories_service,
):
    await InventoryFactory.create_async()
    await InventoryFactory.create_async()

    items, total = await inventories_service.list_inventory()

    assert total == 2
    assert len(items) == 2


async def test_list_inventory_filter_warehouse(
    inventories_service,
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

    items, total = await inventories_service.list_inventory(
        warehouse_id=warehouse1.id,
    )

    assert total == 1
    assert items[0].warehouse_id == warehouse1.id

async def test_list_inventory_filter_product(
    inventories_service,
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

    items, total = await inventories_service.list_inventory(
        product_id=product1.id,
    )

    assert total == 1
    assert items[0].product_id == product1.id

async def test_list_inventory_order_by_quantity_desc(
    inventories_service,
):
    await InventoryFactory.create_async(quantity=Decimal("5"))
    await InventoryFactory.create_async(quantity=Decimal("10"))

    items, _ = await inventories_service.list_inventory(
        order_by=[
            ("quantity", True),
        ],
    )

    assert items[0].quantity == Decimal("10")
    assert items[1].quantity == Decimal("5")

async def test_list_by_warehouse(
    inventories_service,
):
    warehouse = await WarehouseFactory.create_async()

    await InventoryFactory.create_async(warehouse=warehouse)
    await InventoryFactory.create_async(warehouse=warehouse)

    items, total = await inventories_service.list_by_warehouse(
        warehouse.id,
    )

    assert total == 2
    assert len(items) == 2

async def test_list_by_product(
    inventories_service,
):
    product = await ProductFactory.create_async()

    await InventoryFactory.create_async(product=product)
    await InventoryFactory.create_async(product=product)

    items, total = await inventories_service.list_by_product(
        product.id,
    )

    assert total == 2
    assert len(items) == 2


async def test_list_in_stock(
    inventories_service,
):
    await InventoryFactory.create_async(
        quantity=Decimal("10"),
        reserved=Decimal("5"),
    )

    await InventoryFactory.create_async(
        quantity=Decimal("5"),
        reserved=Decimal("5"),
    )

    items, total = await inventories_service.list_in_stock()

    assert total == 1
    assert items[0].quantity == Decimal("10")


async def test_warehouse_summary(
    inventories_service,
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

    summary = await inventories_service.warehouse_summary(
        warehouse.id,
    )

    assert summary.products == 2
    assert summary.quantity == Decimal("15")
    assert summary.reserved == Decimal("4")
    assert summary.available == Decimal("11")


async def test_warehouse_summary_empty(
    inventories_service,
):
    warehouse = await WarehouseFactory.create_async()

    summary = await inventories_service.warehouse_summary(
        warehouse.id,
    )

    assert summary.products == 0
    assert summary.quantity == Decimal("0")
    assert summary.reserved == Decimal("0")
    assert summary.available == Decimal("0")


async def test_list_inventory_pagination(
    inventories_service,
):
    await InventoryFactory.create_batch_async(5)

    items, total = await inventories_service.list_inventory(
        limit=2,
        offset=2,
    )

    assert total == 5
    assert len(items) == 2

