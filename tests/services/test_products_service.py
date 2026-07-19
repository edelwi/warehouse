import pytest
from uuid6 import uuid7

from app.exceptions.common import ProductNotFound
from app.schemas import product
from tests.factories.product import ProductFactory


async def test_require(
    products_service,
):
    instance = await ProductFactory.create_async()

    result = await products_service.require(instance.id)

    assert result.id == instance.id


async def test_require_not_found(
    products_service,
):
    with pytest.raises(ProductNotFound):
        await products_service.require(uuid7())


async def test_require_by_sku(
    products_service,
):
    instance = await ProductFactory.create_async()

    result = await products_service.require_by_sku(instance.sku)

    assert result.id == instance.id
    assert result.sku == instance.sku


async def test_require_by_sku_not_found(
    products_service,
):
    with pytest.raises(ProductNotFound):
        await products_service.require_by_sku("UNKNOWN")


async def test_require_by_barcode(
    products_service,
):
    instance = await ProductFactory.create_async()

    result = await products_service.require_by_barcode(instance.barcode)

    assert result.id == instance.id
    assert result.barcode == instance.barcode


async def test_require_by_barcode_not_found(
    products_service,
):
    with pytest.raises(ProductNotFound):
        await products_service.require_by_barcode("0000000000")


async def test_create_product(
    products_service,
    just_user,
):
    data = product.ProductCreate(
        sku="SKU-001",
        barcode="1234567890123",
        name="Test product",
        description="Description",
        unit="pcs",
        internal_comment="Comment",
    )

    created = await products_service.create_product(data=data, created_by=just_user.id)

    assert created.id is not None
    assert created.sku == "SKU-001"
    assert created.barcode == "1234567890123"
    assert created.name == "Test product"
    assert created.description == "Description"
    assert created.internal_comment == "Comment"
    assert created.is_active is True


async def test_update_product(
    products_service,
    just_user,
):
    instance = await ProductFactory.create_async()

    updated = await products_service.update_product(
        product_id=instance.id,
        data=product.ProductUpdate(
            name="Updated",
            description="Updated description",
        ),
        created_by=just_user.id
    )

    assert updated.id == instance.id
    assert updated.name == "Updated"
    assert updated.description == "Updated description"


async def test_delete_product(
    products_service,
    just_user,
):
    instance = await ProductFactory.create_async()

    deleted = await products_service.delete_product(
        product_id=instance.id,
        created_by=just_user.id
    )

    assert deleted.is_active is False

    loaded = await products_service.require(instance.id)

    assert loaded.is_active is False


async def test_list_products(
    products_service,
):
    await ProductFactory.create_batch_async(3)

    items, total = await products_service.list_products()

    assert total >= 3
    assert len(items) >= 3


async def test_list_products_limit_offset(
    products_service,
):
    await ProductFactory.create_batch_async(5)

    items, total = await products_service.list_products(
        limit=2,
        offset=2,
    )

    assert total >= 5
    assert len(items) == 2


async def test_list_products_order_by_sku(
    products_service,
):
    await ProductFactory.create_async(sku="B")
    await ProductFactory.create_async(sku="A")

    items, _ = await products_service.list_products(
        order_by=[
            ("sku", False),  # ASC
        ],
    )

    skus = [x.sku for x in items]

    assert skus == sorted(skus)