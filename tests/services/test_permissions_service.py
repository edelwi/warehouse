import pytest

from app import models
from app.enums.permission_code import PermissionCode
from app.exceptions.common import PermissionNotFound
from app.schemas.permission import PermissionUpdate
from app.services import PermissionsService
from tests.conftest import create_permissions
from tests.factories.permission import PermissionFactory


async def test_update_permission(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    updated = await permissions_service.update_permission(
        permission.id,
        PermissionUpdate(
            description="Updated description",
        ),
    )

    assert updated.description == "Updated description"
    assert updated.code == permission.code


async def test_delete_permission(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    await permissions_service.delete_permission(
        permission.id,
    )

    assert (
        await permissions_service.get_one_or_none(
            models.Permission.id == permission.id,
        )
        is None
    )


async def test_list_permissions(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    await create_permissions(
        PermissionCode.USERS_READ,
        PermissionCode.USERS_UPDATE,
        PermissionCode.LOGS_READ,
    )

    permissions = await permissions_service.list_permissions()

    assert len(permissions) >= 3


async def test_get_permission(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    found = await permissions_service.get_permission(
        permission.id,
    )

    assert found.id == permission.id


async def test_get_by_code(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    found = await permissions_service.get_by_code(
        permission.code,
    )

    assert found.id == permission.id


async def test_get_by_code_returns_none(
    permissions_service: PermissionsService,
):
    assert (
        await permissions_service.get_by_code(
            "does-not-exist",
        )
        is None
    )


async def test_exists_by_code(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    assert await permissions_service.exists_by_code(
        permission.code,
    )


async def test_exists_by_code_returns_false(
    permissions_service: PermissionsService,
):
    assert not await permissions_service.exists_by_code(
        "missing",
    )


async def test_get_many_by_codes_preserves_order(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    p1 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )
    p2 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_CREATE.value,
    )
    p3 = await PermissionFactory.create_async(
        code=PermissionCode.USERS_UPDATE.value,
    )

    permissions = await permissions_service.get_many_by_codes(
        [
            p3.code,
            p1.code,
            p2.code,
        ],
    )

    assert [p.code for p in permissions] == [
        p3.code,
        p1.code,
        p2.code,
    ]


async def test_get_many_by_codes_skips_missing(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    permissions = await permissions_service.get_many_by_codes(
        [
            permission.code,
            "missing",
        ],
    )

    assert permissions == [permission]


async def test_require_codes(
    permissions_service: PermissionsService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    permissions = await permissions_service.require_codes(
        [permission.code],
    )

    assert permissions == [permission]


async def test_require_codes_raises(
    permissions_service: PermissionsService,
):
    with pytest.raises(PermissionNotFound):
        await permissions_service.require_codes(
            [
                "missing1",
                "missing2",
            ],
        )


async def test_get_many_by_codes_empty_list(
    permissions_service: PermissionsService,
):
    assert await permissions_service.get_many_by_codes([]) == []


async def test_get_many_by_ids_empty_list(
    permissions_service: PermissionsService,
):
    assert await permissions_service.get_many_by_ids([]) == []
