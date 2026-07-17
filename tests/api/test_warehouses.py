import http
from httpx import AsyncClient
from tests.factories.warehouse import WarehouseFactory


async def test_list_warehouses(
    client,
    admin_token,
):
    await WarehouseFactory.create_batch_async(3)

    response = await client.get(
        "/api/warehouses/",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["total"] >= 3
    assert len(data["items"]) >= 3


async def test_get_warehouse(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    response = await client.get(
        f"/api/warehouses/{warehouse.id}",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["id"] == str(warehouse.id)
    assert data["code"] == warehouse.code


async def test_get_warehouse_not_found(
    client,
    admin_token,
):
    response = await client.get(
        "/api/warehouses/00000000-0000-0000-0000-000000000001",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.NOT_FOUND


async def test_get_warehouse_by_code(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    response = await client.get(
        f"/api/warehouses/by-code/{warehouse.code}",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["id"] == str(warehouse.id)
    assert data["code"] == warehouse.code


async def test_create_warehouse(
    client,
    admin_token,
):
    payload = {
        "code": "MAIN",
        "name": "Main warehouse",
        "description": "Main warehouse description",
    }

    response = await client.post(
        "/api/warehouses/",
        json=payload,
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.CREATED

    data = response.json()

    assert data["code"] == payload["code"]
    assert data["name"] == payload["name"]
    assert data["description"] == payload["description"]
    assert data["is_active"] is True


async def test_update_warehouse(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    payload = {
        "name": "Updated warehouse",
        "description": "Updated description",
    }

    response = await client.patch(
        f"/api/warehouses/{warehouse.id}",
        json=payload,
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["name"] == payload["name"]
    assert data["description"] == payload["description"]


async def test_delete_warehouse(
    client,
    admin_token,
):
    warehouse = await WarehouseFactory.create_async()

    response = await client.delete(
        f"/api/warehouses/{warehouse.id}",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["is_active"] is False


async def test_list_warehouses_limit_offset(
    client,
    admin_token,
):
    await WarehouseFactory.create_batch_async(5)

    response = await client.get(
        "/api/warehouses/?limit=2&offset=2",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    data = response.json()

    assert data["limit"] == 2
    assert data["offset"] == 2
    assert len(data["items"]) == 2


async def test_list_warehouses_order_by_code(
    client,
    admin_token,
):
    await WarehouseFactory.create_async(code="B")
    await WarehouseFactory.create_async(code="A")

    response = await client.get(
        "/api/warehouses/?sort=code&direction=asc",
        headers=admin_token,
    )

    assert response.status_code == http.HTTPStatus.OK

    items = response.json()["items"]

    codes = [item["code"] for item in items]

    assert codes == sorted(codes)