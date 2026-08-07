from uuid import uuid4

import pytest
from httpx import AsyncClient

from app.enums.permission_code import PERMISSION_READ_PERMISSIONS, PermissionCode, PERMISSION_WRITE_PERMISSIONS
from tests.factories.permission import PermissionFactory


@pytest.mark.asyncio
async def test_list_permissions(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_READ_PERMISSIONS,
    )

    await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )
    await PermissionFactory.create_async(
        code=PermissionCode.USERS_CREATE.value,
    )
    await PermissionFactory.create_async(
        code=PermissionCode.USERS_UPDATE.value,
    )

    response = await client.get(
        "/api/permissions/",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["total"] >= 3
    assert len(body["items"]) >= 3


@pytest.mark.asyncio
async def test_list_permissions_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    response = await client.get(
        "/api/permissions/",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_permissions_requires_authentication(
    client: AsyncClient,
):
    response = await client.get(
        "/api/permissions/",
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_READ_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.get(
        f"/api/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(permission.id)
    assert body["code"] == permission.code
    assert body["description"] == permission.description


@pytest.mark.asyncio
async def test_get_permission_not_found(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_READ_PERMISSIONS,
    )

    response = await client.get(
        f"/api/permissions/{uuid4()}",
        headers=session.auth_header,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_permission_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.get(
        f"/api/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 403

@pytest.mark.asyncio
async def test_get_permission_requires_authentication(
    client: AsyncClient,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.get(
        f"/api/permissions/{permission.id}",
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_permission_by_code(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_READ_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.get(
        f"/api/permissions/by-code/{permission.code}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(permission.id)
    assert body["code"] == permission.code
    assert body["description"] == permission.description


@pytest.mark.asyncio
async def test_get_permission_by_code_not_found(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_READ_PERMISSIONS,
    )

    response = await client.get(
        "/api/permissions/by-code/users:unknown",
        headers=session.auth_header,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_permission_by_code_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.get(
        f"/api/permissions/by-code/{permission.code}",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_permission_by_code_requires_authentication(
    client: AsyncClient,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.get(
        f"/api/permissions/by-code/{permission.code}",
    )

    assert response.status_code == 401

@pytest.mark.xfail
@pytest.mark.asyncio
async def test_create_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_WRITE_PERMISSIONS,
    )

    response = await client.post(
        "/api/permissions/",
        headers=session.auth_header,
        json={
            "code": PermissionCode.STOCK_MOVEMENTS_RECEIPT.value,
            "description": "khhgkjhvj",
        },
    )

    assert response.status_code == 201

    body = response.json()

    assert body["code"] == PermissionCode.STOCK_MOVEMENTS_RECEIPT.value
    assert body["description"] == "khhgkjhvj"


@pytest.mark.asyncio
async def test_create_permission_duplicate_code(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_WRITE_PERMISSIONS,
    )

    await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.post(
        "/api/permissions/",
        headers=session.auth_header,
        json={
            "code": PermissionCode.USERS_READ.value,
            "description": "Duplicate",
        },
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_create_permission_invalid_code(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_WRITE_PERMISSIONS,
    )

    response = await client.post(
        "/api/permissions/",
        headers=session.auth_header,
        json={
            "code": "abracadabra",
            "description": "Invalid",
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_permission_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    response = await client.post(
        "/api/permissions/",
        headers=session.auth_header,
        json={
            "code": PermissionCode.USERS_READ.value,
            "description": "Read users",
        },
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_permission_requires_authentication(
    client: AsyncClient,
):
    response = await client.post(
        "/api/permissions/",
        json={
            "code": PermissionCode.USERS_READ.value,
            "description": "Read users",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
        description="Old description",
    )

    response = await client.patch(
        f"/api/permissions/{permission.id}",
        headers=session.auth_header,
        json={
            "description": "New description",
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(permission.id)
    assert body["code"] == PermissionCode.USERS_READ.value
    assert body["description"] == "New description"


@pytest.mark.asyncio
async def test_update_permission_not_found(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_WRITE_PERMISSIONS,
    )

    response = await client.patch(
        f"/api/permissions/{uuid4()}",
        headers=session.auth_header,
        json={
            "description": "Updated",
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_permission_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.patch(
        f"/api/permissions/{permission.id}",
        headers=session.auth_header,
        json={
            "description": "Updated",
        },
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_update_permission_requires_authentication(
    client: AsyncClient,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.patch(
        f"/api/permissions/{permission.id}",
        json={
            "description": "Updated",
        },
    )

    assert response.status_code == 401

@pytest.mark.xfail
@pytest.mark.asyncio
async def test_update_permission_empty_payload(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
        description="Original",
    )

    response = await client.patch(
        f"/api/permissions/{permission.id}",
        headers=session.auth_header,
        json={},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["code"] == PermissionCode.USERS_READ.value
    assert body["description"] == "Original"


@pytest.mark.asyncio
async def test_delete_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.delete(
        f"/api/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 204

    response = await client.get(
        f"/api/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_permission_not_found(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=PERMISSION_WRITE_PERMISSIONS,
    )

    response = await client.delete(
        f"/api/permissions/{uuid4()}",
        headers=session.auth_header,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_permission_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.delete(
        f"/api/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_delete_permission_requires_authentication(
    client: AsyncClient,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.delete(
        f"/api/permissions/{permission.id}",
    )

    assert response.status_code == 401


