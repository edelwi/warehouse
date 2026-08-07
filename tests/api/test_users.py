from uuid import uuid4

import pytest
from httpx import AsyncClient

from app.enums.permission_code import PermissionCode, USER_WRITE_PERMISSIONS
from app.services import UsersService
from tests.factories.role import RoleFactory
from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_list_users(
    client: AsyncClient,
    login_user,
):

    auth = await login_user(
        permissions=[
            PermissionCode.USERS_READ,
            PermissionCode.USERS_CREATE,
        ],
    )

    created_users = await UserFactory.create_batch_async(3)

    response = await client.get(
        "/api/users/",
        headers=auth.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    # assert body["total"] >= 3
    # assert len(body["items"]) >= 3

    assert body["total"] >= 4  # login + 3 created
    assert body["limit"] == 20
    assert body["offset"] == 0

    emails = {item["email"] for item in body["items"]}

    for user in created_users:
        assert user.email in emails


@pytest.mark.asyncio
async def test_list_users_pagination(
    client: AsyncClient,
    login_user,
):
    auth = await login_user(
        permissions=[
            PermissionCode.USERS_READ,
        ],
    )

    await UserFactory.create_batch_async(10)

    response = await client.get(
        "/api/users/",
        params={
            "limit": 3,
            "offset": 4,
        },
        headers=auth.auth_header
    )

    assert response.status_code == 200

    body = response.json()

    assert body["limit"] == 3
    assert body["offset"] == 4
    assert body["total"] >= 11
    assert len(body["items"]) == 3


@pytest.mark.asyncio
async def test_list_users_requires_permission(
    client: AsyncClient,
    login_user,
):
    auth = await login_user()

    response = await client.get(
        "/api/users/",
        headers=auth.auth_header,
    )

    assert response.status_code == 403

@pytest.mark.asyncio
async def test_list_users_requires_authentication(
    client: AsyncClient,
):
    response = await client.get(
        "/api/users/",
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_user(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_READ,
        ],
    )

    user = await UserFactory.create_async()

    response = await client.get(
        f"/api/users/{user.id}/",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(user.id)
    assert body["email"] == user.email
    assert body["first_name"] == user.first_name
    assert body["last_name"] == user.last_name


@pytest.mark.asyncio
async def test_get_user_not_found(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_READ,
        ],
    )

    response = await client.get(
        f"/api/users/{uuid4()}/",
        headers=session.auth_header,
    )

    assert response.status_code == 404

@pytest.mark.asyncio
async def test_get_user_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    user = await UserFactory.create_async()

    response = await client.get(
        f"/api/users/{user.id}/",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_user_requires_authentication(
    client: AsyncClient,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    response = await client.get(
        f"/api/users/{user.id}/",
    )

    assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_user(
    client: AsyncClient,
    login_user,
    users_service: UsersService,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_CREATE,
        ],
    )

    role = await RoleFactory.create_async()

    response = await client.post(
        "/api/users/",
        headers=session.auth_header,
        json={
            "first_name": "Alice",
            "last_name": "Smith",
            "email": "alice@example.com",
            "password": "Secret123!",
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 201

    body = response.json()

    assert body["email"] == "alice@example.com"
    assert body["first_name"] == "Alice"
    assert body["last_name"] == "Smith"

    created = await users_service.get_by_email("alice@example.com")

    assert created is not None

    assert created.password_hash != "Secret123!"

    assert users_service.password_service.verify(
        "Secret123!",
        created.password_hash,
    )

@pytest.mark.asyncio
async def test_create_user_duplicate_email(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_CREATE,
        ],
    )

    await UserFactory.create_async(
        email="john@example.com",
    )

    role = await RoleFactory.create_async()

    response = await client.post(
        "/api/users/",
        headers=session.auth_header,
        json={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password": "Secret123!",
            "role_ids": [str(role.id)],
        },
    )
    print(f">>>>> {response.json()=}")
    assert response.status_code == 409

@pytest.mark.asyncio
async def test_create_user_unknown_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_CREATE,
        ],
    )

    response = await client.post(
        "/api/users/",
        headers=session.auth_header,
        json={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password": "Secret123!",
            "role_ids": [str(uuid4())],
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_user_weak_password(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_CREATE,
        ],
    )

    role = await RoleFactory.create_async()

    response = await client.post(
        "/api/users/",
        headers=session.auth_header,
        json={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password": "123",
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 400

@pytest.mark.asyncio
async def test_create_user_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    role = await RoleFactory.create_async()

    response = await client.post(
        "/api/users/",
        headers=session.auth_header,
        json={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password": "Secret123!",
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 403

@pytest.mark.asyncio
async def test_create_user_requires_authentication(
    client: AsyncClient,
):
    role = await RoleFactory.create_async()

    response = await client.post(
        "/api/users/",
        json={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password": "Secret123!",
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_replace_roles(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_UPDATE,
            PermissionCode.ROLES_UPDATE,
        ],
    )

    old_role = await RoleFactory.create_async()
    new_role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[old_role],
    )

    response = await client.put(
        f"/api/users/{user.id}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(new_role.id)],
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body["roles"]) == 1
    assert body["roles"][0]["id"] == str(new_role.id)


@pytest.mark.asyncio
async def test_replace_roles_unknown_user(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_UPDATE,
            PermissionCode.ROLES_UPDATE,
        ],
    )

    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/users/{uuid4()}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 404

@pytest.mark.asyncio
async def test_replace_roles_unknown_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=[
            PermissionCode.USERS_UPDATE,
            PermissionCode.ROLES_UPDATE,
        ],
    )

    user = await UserFactory.create_async()

    response = await client.put(
        f"/api/users/{user.id}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(uuid4())],
        },
    )

    assert response.status_code == 404

@pytest.mark.asyncio
async def test_replace_roles_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/users/{user.id}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_replace_roles_requires_authentication(
    client: AsyncClient,
):
    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.put(
        f"/api/users/{user.id}/roles",
        json={
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_add_roles(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role1 = await RoleFactory.create_async()
    role2 = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role1],
    )

    response = await client.post(
        f"/api/users/{user.id}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(role2.id)],
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body["roles"]) == 2

    ids = {
        role["id"]
        for role in body["roles"]
    }

    assert ids == {
        str(role1.id),
        str(role2.id),
    }


@pytest.mark.asyncio
async def test_add_roles_does_not_duplicate(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
    )

    response = await client.post(
        f"/api/users/{user.id}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body["roles"]) == 1


@pytest.mark.asyncio
async def test_add_roles_unknown_user(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    response = await client.post(
        f"/api/users/{uuid4()}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_add_roles_unknown_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    user = await UserFactory.create_async()

    response = await client.post(
        f"/api/users/{user.id}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(uuid4())],
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_add_roles_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.post(
        f"/api/users/{user.id}/roles",
        headers=session.auth_header,
        json={
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_add_roles_requires_authentication(
    client: AsyncClient,
):
    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.post(
        f"/api/users/{user.id}/roles",
        json={
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_add_roles_requires_authentication(
    client: AsyncClient,
):
    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.post(
        f"/api/users/{user.id}/roles",
        json={
            "role_ids": [str(role.id)],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_remove_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role1 = await RoleFactory.create_async()
    role2 = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role1, role2],
    )

    response = await client.delete(
        f"/api/users/{user.id}/roles/{role1.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body["roles"]) == 1
    assert body["roles"][0]["id"] == str(role2.id)

@pytest.mark.asyncio
async def test_remove_absent_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role1 = await RoleFactory.create_async()
    role2 = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role1],
    )

    response = await client.delete(
        f"/api/users/{user.id}/roles/{role2.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body["roles"]) == 1
    assert body["roles"][0]["id"] == str(role1.id)

@pytest.mark.asyncio
async def test_remove_role_unknown_user(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    response = await client.delete(
        f"/api/users/{uuid4()}/roles/{role.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 404

@pytest.mark.asyncio
async def test_remove_role_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.delete(
        f"/api/users/{user.id}/roles/{role.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_remove_role_requires_authentication(
    client: AsyncClient,
):
    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.delete(
        f"/api/users/{user.id}/roles/{role.id}",
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_add_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role1 = await RoleFactory.create_async()
    role2 = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role1],
    )

    response = await client.post(
        f"/api/users/{user.id}/roles/{role2.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body["roles"]) == 2

    ids = {
        role["id"]
        for role in body["roles"]
    }

    assert ids == {
        str(role1.id),
        str(role2.id),
    }

@pytest.mark.asyncio
async def test_add_role_does_not_duplicate(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
    )

    response = await client.post(
        f"/api/users/{user.id}/roles/{role.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body["roles"]) == 1

@pytest.mark.asyncio
async def test_add_role_unknown_user(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    role = await RoleFactory.create_async()

    response = await client.post(
        f"/api/users/{uuid4()}/roles/{role.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 404

@pytest.mark.asyncio
async def test_add_role_unknown_role(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=USER_WRITE_PERMISSIONS,
    )

    user = await UserFactory.create_async()

    response = await client.post(
        f"/api/users/{user.id}/roles/{uuid4()}",
        headers=session.auth_header,
    )

    assert response.status_code == 404

@pytest.mark.asyncio
async def test_add_role_requires_permission(
    client: AsyncClient,
    login_user,
):
    session = await login_user()

    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.post(
        f"/api/users/{user.id}/roles/{role.id}",
        headers=session.auth_header,
    )

    assert response.status_code == 403

@pytest.mark.asyncio
async def test_add_role_requires_authentication(
    client: AsyncClient,
):
    user = await UserFactory.create_async()
    role = await RoleFactory.create_async()

    response = await client.post(
        f"/api/users/{user.id}/roles/{role.id}",
    )

    assert response.status_code == 401