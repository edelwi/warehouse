from uuid import uuid4

import pytest
from httpx import AsyncClient

from app.enums.permission_code import (
    ROLE_READ_PERMISSIONS,
    ROLE_WRITE_PERMISSIONS,
    PermissionCode,
)
from tests.conftest import create_permissions
from tests.factories.permission import PermissionFactory
from tests.factories.role import RoleFactory


@pytest.mark.asyncio
async def test_list_roles(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_READ_PERMISSIONS,
    )

    await RoleFactory.create_batch_async(3)

    response = await client.get(
        "/api/roles/",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["total"] >= 3
    assert len(body["items"]) >= 3


@pytest.mark.asyncio
async def test_list_roles_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    response = await client.get(
        "/api/roles/",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_roles_requires_authentication(
    client: AsyncClient,
):
    response = await client.get("/api/roles/")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_READ_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    response = await client.get(
        f"/api/roles/{role.id}/",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(role.id)
    assert body["name"] == role.name


@pytest.mark.asyncio
async def test_get_role_not_found(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_READ_PERMISSIONS,
    )

    response = await client.get(
        f"/api/roles/{uuid4()}/",
        headers=session.auth_header,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_role_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    role = await RoleFactory.create_async()

    response = await client.get(
        f"/api/roles/{role.id}/",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_role_requires_authentication(
    client: AsyncClient,
):
    role = await RoleFactory.create_async()

    response = await client.get(
        f"/api/roles/{role.id}/",
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )
    permission1 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    permission2 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_UPDATE.value,
    )
    response = await client.post(
        "/api/roles/",
        headers=session.auth_header,
        json={
            "name": "managers",
            "description": "Managers role",
            "permission_ids": [
                str(permission1.id),
                str(permission2.id),
            ],
        },
    )
    assert response.status_code == 201

    body = response.json()

    assert body["name"] == "managers"
    assert body["description"] == "Managers role"
    body = response.json()

    assert {permission["id"] for permission in body["permissions"]} == {
        str(permission1.id),
        str(permission2.id),
    }


@pytest.mark.asyncio
async def test_create_role_duplicate_name(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    await RoleFactory.create_async(
        name="managers",
    )
    permissions = await create_permissions(
        PermissionCode.USERS_READ,
        PermissionCode.USERS_UPDATE,
    )

    response = await client.post(
        "/api/roles/",
        headers=session.auth_header,
        json={
            "name": "managers",
            "description": "Duplicate",
            "permission_ids": [str(permission.id) for permission in permissions],
        },
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_create_role_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    response = await client.post(
        "/api/roles/",
        headers=session.auth_header,
        json={
            "name": "managers",
            "description": "Managers role",
        },
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_role_requires_authentication(
    client: AsyncClient,
):
    response = await client.post(
        "/api/roles/",
        json={
            "name": "managers",
            "description": "Managers role",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/",
        headers=session.auth_header,
        json={
            "name": "new-name",
            "description": "new-description",
            "permission_ids": [
                str(permission.id),
            ],
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["name"] == "new-name"
    assert body["description"] == "new-description"

    assert {
        permission["id"]
        for permission in body["permissions"]
    } == {
        str(permission.id),
    }


@pytest.mark.asyncio
async def test_update_role_duplicate_name(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    role1 = await RoleFactory.create_async(
        name="admins",
    )

    role2 = await RoleFactory.create_async(
        name="users",
    )

    response = await client.put(
        f"/api/roles/{role2.id}/",
        headers=session.auth_header,
        json={
            "name": role1.name,
            "description": role2.description,
            "permission_ids": [],
        },
    )

    assert response.status_code == 409

@pytest.mark.asyncio
async def test_update_role_not_found(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    response = await client.put(
        f"/api/roles/{uuid4()}/",
        headers=session.auth_header,
        json={
            "name": "role",
            "description": "",
            "permission_ids": [],
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_role_unknown_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/",
        headers=session.auth_header,
        json={
            "name": role.name,
            "description": role.description,
            "permission_ids": [
                str(uuid4()),
            ],
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_role_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/",
        headers=session.auth_header,
        json={
            "name": "new",
            "description": "",
            "permission_ids": [],
        },
    )

    assert response.status_code == 403

@pytest.mark.asyncio
async def test_update_role_requires_authentication(
    client: AsyncClient,
):
    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/",
        json={
            "name": "new",
            "description": "",
            "permission_ids": [],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_replace_permissions(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission1 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    permission2 = await PermissionFactory.create_async(
        code=PermissionCode.LOGS_READ.value,
    )

    role = await RoleFactory.create_async(
        permissions=[permission1],
    )

    response = await client.put(
        f"/api/roles/{role.id}/permissions",
        headers=session.auth_header,
        json={
            "permission_ids": [
                str(permission2.id),
            ],
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert {
        permission["id"]
        for permission in body["permissions"]
    } == {
        str(permission2.id),
    }

@pytest.mark.asyncio
async def test_replace_permissions_empty(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    role = await RoleFactory.create_async(
        permissions=[permission],
    )

    response = await client.put(
        f"/api/roles/{role.id}/permissions",
        headers=session.auth_header,
        json={
            "permission_ids": [],
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["permissions"] == []


@pytest.mark.asyncio
async def test_replace_permissions_unknown_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.put(
        f"/api/roles/{uuid4()}/permissions",
        headers=session.auth_header,
        json={
            "permission_ids": [
                str(permission.id),
            ],
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_replace_permissions_unknown_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/permissions",
        headers=session.auth_header,
        json={
            "permission_ids": [
                str(uuid4()),
            ],
        },
    )

    assert response.status_code == 404

@pytest.mark.asyncio
async def test_replace_permissions_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/permissions",
        headers=session.auth_header,
        json={
            "permission_ids": [],
        },
    )

    assert response.status_code == 403

@pytest.mark.asyncio
async def test_replace_permissions_requires_authentication(
    client: AsyncClient,
):
    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/permissions",
        json={
            "permission_ids": [],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_add_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission1 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    permission2 = await PermissionFactory.create_async(
        code=PermissionCode.LOGS_READ.value,
    )

    role = await RoleFactory.create_async(
        permissions=[permission1],
    )

    response = await client.post(
        f"/api/roles/{role.id}/permissions/{permission2.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert {
        permission["id"]
        for permission in body["permissions"]
    } == {
        str(permission1.id),
        str(permission2.id),
    }


@pytest.mark.asyncio
async def test_add_permission_does_not_duplicate(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    role = await RoleFactory.create_async(
        permissions=[permission],
    )

    response = await client.post(
        f"/api/roles/{role.id}/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body["permissions"]) == 1


@pytest.mark.asyncio
async def test_add_permission_unknown_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.post(
        f"/api/roles/{uuid4()}/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_add_permission_unknown_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    response = await client.post(
        f"/api/roles/{role.id}/permissions/{uuid4()}",
        headers=session.auth_header,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_add_permission_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    role = await RoleFactory.create_async()
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.post(
        f"/api/roles/{role.id}/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_add_permission_requires_authentication(
    client: AsyncClient,
):
    role = await RoleFactory.create_async()
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.post(
        f"/api/roles/{role.id}/permissions/{permission.id}",
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_remove_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission1 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    permission2 = await PermissionFactory.create_async(
        code=PermissionCode.LOGS_READ.value,
    )

    role = await RoleFactory.create_async(
        permissions=[
            permission1,
            permission2,
        ],
    )

    response = await client.delete(
        f"/api/roles/{role.id}/permissions/{permission1.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert {
        permission["id"]
        for permission in body["permissions"]
    } == {
        str(permission2.id),
    }


@pytest.mark.asyncio
async def test_remove_absent_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission1 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    permission2 = await PermissionFactory.create_async(
        code=PermissionCode.LOGS_READ.value,
    )

    role = await RoleFactory.create_async(
        permissions=[permission1],
    )

    response = await client.delete(
        f"/api/roles/{role.id}/permissions/{permission2.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert {
        permission["id"]
        for permission in body["permissions"]
    } == {
        str(permission1.id),
    }


@pytest.mark.asyncio
async def test_remove_permission_unknown_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.delete(
        f"/api/roles/{uuid4()}/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_remove_permission_unknown_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=ROLE_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    response = await client.delete(
        f"/api/roles/{role.id}/permissions/{uuid4()}",
        headers=session.auth_header,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_remove_permission_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    role = await RoleFactory.create_async()
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.delete(
        f"/api/roles/{role.id}/permissions/{permission.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_remove_permission_requires_authentication(
    client: AsyncClient,
):
    role = await RoleFactory.create_async()
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    response = await client.delete(
        f"/api/roles/{role.id}/permissions/{permission.id}",
    )

    assert response.status_code == 401


