from uuid import uuid4

import pytest

from app.enums.permission_code import PermissionCode
from app.exceptions.common import RoleNotFound
from app.services import RolesService
from tests.conftest import create_permissions
from tests.factories.permission import PermissionFactory
from tests.factories.role import RoleFactory


@pytest.mark.asyncio
async def test_list_roles(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    await RoleFactory.create_batch_async(3)

    roles = await roles_service.list_roles()

    assert len(roles) >= 3


@pytest.mark.asyncio
async def test_require_returns_role(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    found = await roles_service.require(role.id)

    assert found.id == role.id


@pytest.mark.asyncio
async def test_require_raises_role_not_found(
    roles_service: RolesService,
):
    with pytest.raises(RoleNotFound):
        await roles_service.require(uuid4())


@pytest.mark.asyncio
async def test_require_many_preserves_order(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role1 = await RoleFactory.create_async()
    role2 = await RoleFactory.create_async()
    role3 = await RoleFactory.create_async()

    roles = await roles_service.require_many(
        [
            role3.id,
            role1.id,
            role2.id,
        ]
    )

    assert [role.id for role in roles] == [
        role3.id,
        role1.id,
        role2.id,
    ]


@pytest.mark.asyncio
async def test_require_many_empty(
    roles_service: RolesService,
):
    assert await roles_service.require_many([]) == []


@pytest.mark.asyncio
async def test_require_many_raises_role_not_found(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    with pytest.raises(RoleNotFound):
        await roles_service.require_many(
            [
                role.id,
                uuid4(),
            ]
        )

@pytest.mark.asyncio
async def test_require_with_permissions(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permissions = await create_permissions(
        PermissionCode.USERS_READ,
        PermissionCode.USERS_UPDATE,
    )

    role = await RoleFactory.create_async(
        permissions=permissions,
    )

    loaded = await roles_service.require_with_permissions(
        role.id,
    )

    assert {p.id for p in loaded.permissions} == {
        permissions[0].id,
        permissions[1].id,
    }


@pytest.mark.asyncio
async def test_replace_permissions(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    old_permissions = await create_permissions(
        PermissionCode.USERS_READ,
        PermissionCode.USERS_UPDATE,
    )
    new_permissions = await create_permissions(
        PermissionCode.USERS_DELETE,
        PermissionCode.LOGS_READ,
    )

    role = await RoleFactory.create_async(
        permissions=old_permissions,
    )

    await roles_service.replace_permissions(
        role.id,
        [p.id for p in new_permissions],
    )

    updated = await roles_service.require_with_permissions(
        role.id,
    )

    assert {p.id for p in updated.permissions} == {
        new_permissions[0].id,
        new_permissions[1].id,
    }


@pytest.mark.asyncio
async def test_add_permissions(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission1 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )
    permission2 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_UPDATE.value,
    )

    role = await RoleFactory.create_async(
        permissions=[permission1],
    )

    await roles_service.add_permissions(
        role.id,
        [permission2.id],
    )

    updated = await roles_service.require_with_permissions(role.id)

    assert {p.id for p in updated.permissions} == {
        permission1.id,
        permission2.id,
    }


@pytest.mark.asyncio
async def test_add_permissions_does_not_duplicate(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    role = await RoleFactory.create_async(
        permissions=[permission],
    )

    await roles_service.add_permissions(
        role.id,
        [permission.id],
    )

    updated = await roles_service.require_with_permissions(role.id)

    assert len(updated.permissions) == 1
    assert updated.permissions[0].id == permission.id


@pytest.mark.asyncio
async def test_remove_permissions(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permissions = await create_permissions(
        PermissionCode.USERS_READ,
        PermissionCode.USERS_UPDATE,
        PermissionCode.LOGS_READ,
    )

    role = await RoleFactory.create_async(
        permissions=permissions,
    )

    await roles_service.remove_permissions(
        role.id,
        [permissions[1].id],
    )

    updated = await roles_service.require_with_permissions(role.id)

    assert {p.id for p in updated.permissions} == {
        permissions[0].id,
        permissions[2].id,
    }


@pytest.mark.asyncio
async def test_remove_permissions_ignores_unknown_permissions(
    roles_service: RolesService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permissions = await create_permissions(
        PermissionCode.USERS_READ,
        PermissionCode.USERS_UPDATE,
    )

    role = await RoleFactory.create_async(
        permissions=permissions,
    )

    await roles_service.remove_permissions(
        role.id,
        [uuid4()],
    )

    updated = await roles_service.require_with_permissions(role.id)

    assert {p.id for p in updated.permissions} == {
        permissions[0].id,
        permissions[1].id,
    }