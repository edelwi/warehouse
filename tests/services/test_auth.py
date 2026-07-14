from datetime import datetime, timezone, timedelta
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.current_user import CurrentUser
from app.enums.permission_code import PermissionCode
from app.exceptions.auth import InvalidCredentials, UserInactive
from app.schemas.auth import LoginRequest, RefreshRequest, LogoutRequest
from app.services import AuthService, PasswordService, JwtService, RefreshTokensService
from tests.factories.permission import PermissionFactory
from tests.factories.role import RoleFactory
from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_login_success(
    auth_service: AuthService,
    password_service: PasswordService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()
    user = await UserFactory.create_async(
        password_hash=password_service.hash("secret-password"),
        roles=[role],
        is_active=True,
    )

    request = LoginRequest(
        email=user.email,
        password="secret-password",
    )

    tokens = await auth_service.login(request)

    assert tokens.access_token
    assert tokens.refresh_token

    issued = auth_service.jwt_service.decode_refresh_token(tokens.refresh_token)

    stored = await auth_service.refresh_tokens_service.get_by_jti(
        issued.payload.jti,
    )

    assert stored is not None
    assert stored.user_id == user.id


@pytest.mark.asyncio
async def test_login_unknown_email(
    auth_service: AuthService,
):
    request = LoginRequest(
        email="unknown@example.com",
        password="secret",
    )

    with pytest.raises(InvalidCredentials):
        await auth_service.login(request)


@pytest.mark.asyncio
async def test_login_wrong_password(
    auth_service: AuthService,
    password_service: PasswordService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        password_hash=password_service.hash("correct-password"),
        roles=[role],
    )

    request = LoginRequest(
        email=user.email,
        password="wrong-password",
    )

    with pytest.raises(InvalidCredentials):
        await auth_service.login(request)


@pytest.mark.asyncio
async def test_login_inactive_user(
    auth_service: AuthService,
    password_service: PasswordService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        password_hash=password_service.hash("secret-password"),
        roles=[role],
        is_active=False,
    )

    request = LoginRequest(
        email=user.email,
        password="secret-password",
    )

    with pytest.raises(UserInactive):
        await auth_service.login(request)


@pytest.mark.asyncio
async def test_authenticate_success(
    auth_service: AuthService,
    jwt_service: JwtService,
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
        is_active=True,
    )

    access = jwt_service.create_access_token(
        user_id=user.id,
    )

    current_user = await auth_service.authenticate(
        access.token,
    )

    assert current_user.id == user.id
    assert current_user.email == user.email
    assert PermissionCode.USERS_READ in current_user.permissions


@pytest.mark.asyncio
async def test_authenticate_user_not_found(
    auth_service: AuthService,
    jwt_service: JwtService,
):
    access = jwt_service.create_access_token(
        user_id=uuid4(),
    )

    with pytest.raises(InvalidCredentials):
        await auth_service.authenticate(access.token)


@pytest.mark.asyncio
async def test_authenticate_inactive_user(
    auth_service: AuthService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
        is_active=False,
    )

    access = jwt_service.create_access_token(
        user_id=user.id,
    )

    with pytest.raises(UserInactive):
        await auth_service.authenticate(access.token)


@pytest.mark.asyncio
async def test_refresh_success(
    auth_service: AuthService,
    jwt_service: JwtService,
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
        is_active=True,
    )

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    result = await auth_service.refresh(
        RefreshRequest(
            refresh_token=issued.token,
        ),
    )

    assert result.access_token
    assert result.refresh_token

    old = await refresh_tokens_service.get_by_jti(
        issued.payload.jti,
    )

    assert old.revoked_at is not None

    new_issued = jwt_service.decode_refresh_token(
        result.refresh_token,
    )

    new = await refresh_tokens_service.get_by_jti(
        new_issued.payload.jti,
    )

    assert new is not None
    assert new.revoked_at is None
    assert new.user_id == user.id


@pytest.mark.asyncio
async def test_refresh_revoked_token(
    auth_service: AuthService,
    jwt_service: JwtService,
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
    )

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    token = await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    await refresh_tokens_service.revoke(token)

    with pytest.raises(InvalidCredentials):
        await auth_service.refresh(
            RefreshRequest(
                refresh_token=issued.token,
            ),
        )

@pytest.mark.asyncio
async def test_refresh_expired_token(
    auth_service: AuthService,
    jwt_service: JwtService,
    refresh_tokens_service: RefreshTokensService,
    db_session: AsyncSession,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
    )

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    token = await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    token.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)

    await db_session.flush()

    with pytest.raises(InvalidCredentials):
        await auth_service.refresh(
            RefreshRequest(
                refresh_token=issued.token,
            ),
        )

@pytest.mark.asyncio
async def test_refresh_inactive_user(
    auth_service: AuthService,
    jwt_service: JwtService,
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
        is_active=False,
    )

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    with pytest.raises(UserInactive):
        await auth_service.refresh(
            RefreshRequest(
                refresh_token=issued.token,
            ),
        )

@pytest.mark.asyncio
async def test_logout_revokes_token(
    auth_service: AuthService,
    jwt_service: JwtService,
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
    )

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    await auth_service.logout(
        LogoutRequest(
            refresh_token=issued.token,
        ),
    )

    stored = await refresh_tokens_service.get_by_jti(
        issued.payload.jti,
    )

    assert stored.revoked_at is not None


@pytest.mark.asyncio
async def test_me_returns_current_user(
    auth_service: AuthService,
):
    current = CurrentUser(
        id=uuid4(),
        email="user@example.com",
        permissions=frozenset(),
    )

    result = await auth_service.me(current)

    assert result is current