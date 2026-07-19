import pytest
from advanced_alchemy.filters import OrderBy
from uuid6 import uuid7

from app import models
from app.exceptions.common import WarehouseNotFound
from app.schemas import warehouse
from tests.factories.user import UserFactory
from tests.factories.warehouse import WarehouseFactory


async def test_require(
    warehouses_service,
):
    instance = await WarehouseFactory.create_async()

    result = await warehouses_service.require(instance.id)

    assert result.id == instance.id


async def test_require_not_found(
    warehouses_service,
):
    with pytest.raises(WarehouseNotFound):
        await warehouses_service.require(uuid7())


async def test_require_by_code(
    warehouses_service,
):
    instance = await WarehouseFactory.create_async()

    result = await warehouses_service.require_by_code(instance.code)

    assert result.id == instance.id
    assert result.code == instance.code


async def test_require_by_code_not_found(
    warehouses_service,
):
    with pytest.raises(WarehouseNotFound):
        await warehouses_service.require_by_code("UNKNOWN")


async def test_create_warehouse(
    warehouses_service,
):
    wh_user = await UserFactory.create_async()
    data = warehouse.WarehouseCreate(
        code="MAIN",
        name="Main warehouse",
        description="Main warehouse description",
    )

    created = await warehouses_service.create_warehouse(
        data=data, created_by=wh_user.id
    )

    assert created.id is not None
    assert created.code == "MAIN"
    assert created.name == "Main warehouse"
    assert created.description == "Main warehouse description"
    assert created.is_active is True


async def test_update_warehouse(
    warehouses_service,
):
    wh_user = await UserFactory.create_async()
    instance = await WarehouseFactory.create_async()

    updated = await warehouses_service.update_warehouse(
        warehouse_id=instance.id,
        data=warehouse.WarehouseUpdate(
            name="Updated",
            description="Updated description",
        ),
        created_by=wh_user.id,
    )

    assert updated.id == instance.id
    assert updated.name == "Updated"
    assert updated.description == "Updated description"

    assert updated.code == instance.code
    assert updated.is_active == instance.is_active


async def test_delete_warehouse(
    warehouses_service,
):
    wh_user = await UserFactory.create_async()
    instance = await WarehouseFactory.create_async()

    deleted = await warehouses_service.delete_warehouse(
        warehouse_id=instance.id,
        created_by=wh_user.id,
    )

    assert deleted.is_active is False

    loaded = await warehouses_service.require(instance.id)

    assert loaded.is_active is False
    assert loaded.code == instance.code
    assert loaded.name == instance.name
    assert loaded.description == instance.description


async def test_list_warehouses(
    warehouses_service,
):
    await WarehouseFactory.create_batch_async(3)

    items, total = await warehouses_service.list_warehouses()

    assert total >= 3
    assert len(items) >= 3


async def test_list_warehouses_limit_offset(
    warehouses_service,
):
    await WarehouseFactory.create_batch_async(5)

    items, total = await warehouses_service.list_warehouses(
        limit=2,
        offset=2,
    )

    assert total >= 5
    assert len(items) == 2


async def test_list_warehouses_order_by_code(
    warehouses_service,
):
    await WarehouseFactory.create_async(code="B")
    await WarehouseFactory.create_async(code="A")

    items, _ = await warehouses_service.list_warehouses(
        order_by=[
            ("code", False),  # ASC
        ],
    )

    codes = [x.code for x in items]

    assert codes == sorted(codes)
