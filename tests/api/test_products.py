import http

from tests.factories.product import ProductFactory


async def test_list_products(
    client,
    admin_token,
):
    await ProductFactory.create_batch_async(3)

    response = await client.get(
        "/api/products/",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["total"] >= 3
    assert len(data["items"]) >= 3


async def test_get_product(
    client,
    admin_token,
):
    product = await ProductFactory.create_async()

    response = await client.get(
        f"/api/products/{product.id}",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["id"] == str(product.id)
    assert data["sku"] == product.sku


async def test_get_product_not_found(
    client,
    admin_token,
):
    response = await client.get(
        "/api/products/00000000-0000-0000-0000-000000000001",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.NOT_FOUND


async def test_get_product_by_sku(
    client,
    admin_token,
):
    product = await ProductFactory.create_async()

    response = await client.get(
        f"/api/products/by-sku/{product.sku}",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["id"] == str(product.id)
    assert data["sku"] == product.sku


async def test_get_product_by_barcode(
    client,
    admin_token,
):
    product = await ProductFactory.create_async()

    response = await client.get(
        f"/api/products/by-barcode/{product.barcode}",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["id"] == str(product.id)
    assert data["barcode"] == product.barcode


async def test_create_product(
    client,
    admin_token,
):
    payload = {
        "sku": "SKU-001",
        "barcode": "1234567890123",
        "name": "Test product",
        "description": "Description",
        "unit": "pcs",
        "internal_comment": "Comment",
    }

    response = await client.post(
        "/api/products/",
        json=payload,
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.CREATED

    data = response.json()

    assert data["sku"] == payload["sku"]
    assert data["barcode"] == payload["barcode"]
    assert data["name"] == payload["name"]
    assert data["description"] == payload["description"]
    assert data["internal_comment"] == payload["internal_comment"]
    assert data["is_active"] is True


async def test_update_product(
    client,
    admin_token,
):
    product = await ProductFactory.create_async()

    payload = {
        "name": "Updated product",
        "description": "Updated description",
    }

    response = await client.patch(
        f"/api/products/{product.id}",
        json=payload,
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["name"] == payload["name"]
    assert data["description"] == payload["description"]


async def test_delete_product(
    client,
    admin_token,
):
    product = await ProductFactory.create_async()

    response = await client.delete(
        f"/api/products/{product.id}",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["is_active"] is False


async def test_list_products_limit_offset(
    client,
    admin_token,
):
    await ProductFactory.create_batch_async(5)

    response = await client.get(
        "/api/products/?limit=2&offset=2",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["limit"] == 2
    assert data["offset"] == 2
    assert len(data["items"]) == 2


async def test_list_products_order_by_sku(
    client,
    admin_token,
):
    await ProductFactory.create_async(sku="B")
    await ProductFactory.create_async(sku="A")

    response = await client.get(
        "/api/products/?sort=sku&direction=asc",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    items = response.json()["items"]

    skus = [item["sku"] for item in items]

    assert skus == sorted(skus)