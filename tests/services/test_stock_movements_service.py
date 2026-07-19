from decimal import Decimal

import pytest

from app.enums.stock_movement_operation import StockMovementOperation
from app.exceptions.stock import InsufficientInventory
from app.schemas.stock_movement import StockMovementCreate
from tests.factories.inventory import InventoryFactory
from tests.factories.product import ProductFactory
from tests.factories.user import UserFactory
from tests.factories.warehouse import WarehouseFactory


async def test_receipt_creates_inventory(
    stock_movements_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()
    user = await UserFactory.create_async()

    movement = await stock_movements_service.receipt(
        record=StockMovementCreate(
            warehouse_id=warehouse.id,
            product_id=product.id,
            quantity=Decimal("10"),
        ),
        created_by=user.id,
    )

    inventory = await stock_movements_service.inventories_service.require_by_product_with_details(
        warehouse_id=warehouse.id,
        product_id=product.id,
    )

    assert movement.operation == StockMovementOperation.RECEIPT
    assert inventory.quantity == Decimal("10")
    assert inventory.reserved == Decimal("0")


async def test_receipt_increases_inventory(
    stock_movements_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()
    user = await UserFactory.create_async()

    await stock_movements_service.receipt(
        record=StockMovementCreate(
            warehouse_id=warehouse.id,
            product_id=product.id,
            quantity=Decimal("10"),
        ),
        created_by=user.id,
    )

    await stock_movements_service.receipt(
        record=StockMovementCreate(
            warehouse_id=warehouse.id,
            product_id=product.id,
            quantity=Decimal("5"),
        ),
        created_by=user.id,
    )

    inventory = await stock_movements_service.inventories_service.require_by_product_with_details(
        warehouse_id=warehouse.id,
        product_id=product.id,
    )

    assert inventory.quantity == Decimal("15")


async def test_issue_decreases_inventory(
    stock_movements_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()
    user = await UserFactory.create_async()

    await stock_movements_service.receipt(
        record=StockMovementCreate(
            warehouse_id=warehouse.id,
            product_id=product.id,
            quantity=Decimal("20"),
        ),
        created_by=user.id,
    )

    movement = await stock_movements_service.issue(
        record=StockMovementCreate(
            warehouse_id=warehouse.id,
            product_id=product.id,
            quantity=Decimal("7"),
        ),
        created_by=user.id,
    )

    inventory = await stock_movements_service.inventories_service.require_by_product_with_details(
        warehouse_id=warehouse.id,
        product_id=product.id,
    )

    assert movement.operation == StockMovementOperation.ISSUE
    assert inventory.quantity == Decimal("13")

async def test_issue_without_inventory_raises(
    stock_movements_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()
    user = await UserFactory.create_async()

    with pytest.raises(InsufficientInventory):
        await stock_movements_service.issue(
            record=StockMovementCreate(
                warehouse_id=warehouse.id,
                product_id=product.id,
                quantity=Decimal("1"),
            ),
            created_by=user.id,
        )

async def test_issue_respects_reserved_quantity(
    stock_movements_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()
    user = await UserFactory.create_async()

    warehouse_id = warehouse.id
    product_id = product.id

    inventory = await InventoryFactory.create_async(
        warehouse=warehouse,
        product=product,
        quantity=Decimal("10"),
        reserved=Decimal("8"),
    )

    with pytest.raises(InsufficientInventory):
        await stock_movements_service.issue(
            record=StockMovementCreate(
                warehouse_id=warehouse.id,
                product_id=product.id,
                quantity=Decimal("3"),
            ),
            created_by=user.id,
        )

    refreshed = await stock_movements_service.inventories_service.require_by_product_with_details(
        warehouse_id=warehouse_id,
        product_id=product_id,
    )

    assert refreshed.quantity == inventory.quantity

async def test_receipt_creates_stock_movement(
    stock_movements_service,
):
    warehouse = await WarehouseFactory.create_async()
    product = await ProductFactory.create_async()
    user = await UserFactory.create_async()

    movement = await stock_movements_service.receipt(
        record=StockMovementCreate(
            warehouse_id=warehouse.id,
            product_id=product.id,
            quantity=Decimal("11"),
            comment="test",
        ),
        created_by=user.id,
    )

    loaded = await stock_movements_service.require(movement.id)

    assert loaded.quantity == Decimal("11")
    assert loaded.comment == "test"
    assert loaded.created_by == user.id