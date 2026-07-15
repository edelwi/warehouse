import pytest

from app.enums.permission_code import PermissionCode
from app.exceptions.auth import InvalidCredentials
from app.exceptions.common import RoleNotFound, UserNotFound
from app.schemas import user as user_schema
from app.services import UsersService
from tests.factories.permission import PermissionFactory
from tests.factories.role import RoleFactory
from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_get_by_email(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    found = await users_service.get_by_email(user.email)

    assert found is not None
    assert found.id == user.id


@pytest.mark.asyncio
async def test_get_by_email_returns_none(
    users_service: UsersService,
):
    assert await users_service.get_by_email("missing@example.com") is None


@pytest.mark.asyncio
async def test_require(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    found = await users_service.require(user.id)

    assert found.id == user.id


@pytest.mark.asyncio
async def test_require_missing_raises(
    users_service: UsersService,
):
    from uuid import uuid4

    with pytest.raises(UserNotFound):
        await users_service.require(uuid4())


@pytest.mark.asyncio
async def test_require_with_roles(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role1 = await RoleFactory.create_async()
    role2 = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role1, role2],
    )

    loaded = await users_service.require_with_roles(user.id)

    assert {r.id for r in loaded.roles} == {
        role1.id,
        role2.id,
    }


@pytest.mark.asyncio
async def test_require_with_permissions(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    permission = await PermissionFactory.create_async(
        code=PermissionCode.USERS_READ.value,
    )

    role = await RoleFactory.create_async(
        permissions=[permission],
    )

    user = await UserFactory.create_async(
        roles=[role],
    )

    loaded = await users_service.require_with_permissions(
        user.id,
    )

    assert loaded.roles[0].permissions[0].id == permission.id


@pytest.mark.asyncio
async def test_list_users(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    await UserFactory.create_batch_async(3)

    users = await users_service.list_users()

    assert len(users) >= 3


@pytest.mark.asyncio
async def test_list_users_paged(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    await UserFactory.create_batch_async(5)

    users, total = await users_service.list_users_paged(
        limit=2,
        offset=1,
    )

    assert len(users) == 2
    assert total >= 5


@pytest.mark.asyncio
async def test_create_user(
    users_service: UsersService,
    password_service,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    created = await users_service.create_user(
        user_schema.UserCreate(
            first_name="John",
            last_name="Smith",
            email="john@example.com",
            description="",
            password="Password123!",
            role_ids=[role.id],
        )
    )

    assert created.email == "john@example.com"

    loaded = await users_service.require_with_roles(
        created.id,
    )

    assert loaded.roles[0].id == role.id

    assert password_service.verify(
        "Password123!",
        loaded.password_hash,
    )


@pytest.mark.asyncio
async def test_create_user_requires_roles(
    users_service: UsersService,
):
    from uuid import uuid4

    with pytest.raises(RoleNotFound):
        await users_service.create_user(
            user_schema.UserCreate(
                first_name="John",
                last_name="Smith",
                email="john@example.com",
                description="",
                password="Password123!",
                role_ids=[uuid4()],
            )
        )


@pytest.mark.asyncio
async def test_replace_roles(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    old_role = await RoleFactory.create_async()
    new_role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[old_role],
    )

    updated = await users_service.replace_roles(
        user.id,
        [new_role.id],
    )

    assert {r.id for r in updated.roles} == {
        new_role.id,
    }


@pytest.mark.asyncio
async def test_add_roles(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role1 = await RoleFactory.create_async()
    role2 = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role1],
    )

    updated = await users_service.add_roles(
        user.id,
        [role2.id],
    )

    assert {r.id for r in updated.roles} == {
        role1.id,
        role2.id,
    }


@pytest.mark.asyncio
async def test_add_roles_does_not_duplicate(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
    )

    await users_service.add_roles(
        user.id,
        [role.id],
    )

    updated = await users_service.require_with_roles(
        user.id,
    )

    assert len(updated.roles) == 1


@pytest.mark.asyncio
async def test_remove_roles(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role1 = await RoleFactory.create_async()
    role2 = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role1, role2],
    )

    updated = await users_service.remove_roles(
        user.id,
        [role1.id],
    )

    assert {r.id for r in updated.roles} == {
        role2.id,
    }


@pytest.mark.asyncio
async def test_remove_roles_unknown_role(
    users_service: UsersService,
    set_async_session_in_base_sqlalchemy_factory,
):
    from uuid import uuid4

    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
    )

    updated = await users_service.remove_roles(
        user.id,
        [uuid4()],
    )

    assert len(updated.roles) == 1
    assert updated.roles[0].id == role.id


@pytest.mark.asyncio
async def test_change_password(
    users_service: UsersService,
    password_service,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async(
        password_hash=password_service.hash("old-password"),
    )

    await users_service.change_password(
        user_id=user.id,
        data=user_schema.UserPasswordUpdate(
            current_password="old-password",
            new_password="NewPassword123!",
        ),
    )

    updated = await users_service.require(user.id)

    assert password_service.verify(
        "NewPassword123!",
        updated.password_hash,
    )


@pytest.mark.asyncio
async def test_change_password_invalid_current_password(
    users_service: UsersService,
    password_service,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async(
        password_hash=password_service.hash("old-password"),
    )

    with pytest.raises(InvalidCredentials):
        await users_service.change_password(
            user_id=user.id,
            data=user_schema.UserPasswordUpdate(
                current_password="wrong-password",
                new_password="NewPassword123!",
            ),
        )


@pytest.mark.asyncio
async def test_set_password(
    users_service: UsersService,
    password_service,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    await users_service.set_password(
        user_id=user.id,
        new_password="AnotherPassword123!",
    )

    updated = await users_service.require(user.id)

    assert password_service.verify(
        "AnotherPassword123!",
        updated.password_hash,
    )