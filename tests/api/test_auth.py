import modern_di
import pytest
from httpx import AsyncClient

from app.services import PasswordService, RefreshTokensService, JwtService, UsersService, AuthService
from tests.factories.role import RoleFactory
from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_login_success(
    client: AsyncClient,
    password_service: PasswordService,
    # di_container: modern_di.Container,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
        is_active=True,
        password_hash=password_service.hash("secret-password"),
    )
    # auth_service = await di_container.resolve(AuthService)
    #
    # print("AUTH SERVICE:", id(auth_service))
    # print("AUTH SESSION:", id(auth_service.session))
    # print("AUTH BIND:", id(auth_service.session.bind))
    response = await client.post(
        "/api/login",
        json={
            "email": user.email,
            "password": "secret-password",
        },
    )
    print("STATUS:", response.status_code)
    print("BODY:", response.text)
    assert response.status_code == 200

    body = response.json()

    assert "access_token" in body
    assert "refresh_token" in body


@pytest.mark.asyncio
async def test_login_unknown_email(
    client: AsyncClient,
):
    response = await client.post(
        "/api/login",
        json={
            "email": "unknown@example.com",
            "password": "secret",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_wrong_password(
    client: AsyncClient,
    password_service: PasswordService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
        password_hash=password_service.hash("correct-password"),
    )

    response = await client.post(
        "/api/login",
        json={
            "email": user.email,
            "password": "wrong-password",
        },
    )

    assert response.status_code == 401

@pytest.mark.asyncio
async def test_login_inactive_user(
    client: AsyncClient,
    password_service: PasswordService,
    set_async_session_in_base_sqlalchemy_factory,
):
    role = await RoleFactory.create_async()

    user = await UserFactory.create_async(
        roles=[role],
        is_active=False,
        password_hash=password_service.hash("secret-password"),
    )

    response = await client.post(
        "/api/login",
        json={
            "email": user.email,
            "password": "secret-password",
        },
    )

    assert response.status_code == 403

    body = response.json()

    assert body["detail"] == "User account is inactive"


@pytest.mark.asyncio
async def test_refresh_success(
    client: AsyncClient,
    login,
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert "access_token" in body
    assert "refresh_token" in body

    old = jwt_service.decode_refresh_token(
        tokens["refresh_token"],
    )

    new = jwt_service.decode_refresh_token(
        body["refresh_token"],
    )

    assert old.payload.jti != new.payload.jti

    old_token = await refresh_tokens_service.get_by_jti(
        old.payload.jti,
    )

    assert old_token is not None
    assert old_token.revoked_at is not None

@pytest.mark.asyncio
async def test_refresh_cannot_be_used_twice(
    client: AsyncClient,
    login,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 200

    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 401

    body = response.json()

    assert body["detail"] == "Invalid email or password"


@pytest.mark.asyncio
async def test_logout_revokes_refresh_token(
    client: AsyncClient,
    login,
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/logout",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 204

    issued = jwt_service.decode_refresh_token(
        tokens["refresh_token"],
    )

    stored = await refresh_tokens_service.get_by_jti(
        issued.payload.jti,
    )

    assert stored is not None
    assert stored.revoked_at is not None


@pytest.mark.asyncio
async def test_logout_twice(
    client: AsyncClient,
    login,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/logout",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 204

    response = await client.post(
        "/api/logout",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 204


@pytest.mark.asyncio
async def test_me_success(
    client: AsyncClient,
    login,
    users_service: UsersService,
    jwt_service: JwtService,
):
    response = await login()
    tokens = response.get("body", [])
    issued = jwt_service.decode(tokens["access_token"])

    user_id = issued.payload.sub
    user = await users_service.require_with_permissions(user_id)

    for role in user.roles:
        for permission in role.permissions:
            print(permission.code)


    response = await client.get(
        "/api/me",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}",
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert "id" in body
    assert "email" in body


@pytest.mark.asyncio
async def test_me_without_token(
    client: AsyncClient,
):
    response = await client.get("/api/me")

    assert response.status_code == 401

@pytest.mark.asyncio
async def test_me_with_refresh_token(
    client: AsyncClient,
    login,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.get(
        "/api/me",
        headers={
            "Authorization": f"Bearer {tokens['refresh_token']}",
        },
    )

    assert response.status_code == 401

    body = response.json()

    assert body["detail"] == "Invalid token type"


@pytest.mark.asyncio
async def test_me_invalid_token(
    client: AsyncClient,
):
    response = await client.get(
        "/api/me",
        headers={
            "Authorization": "Bearer abc.def.ghi",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_twice(
    client: AsyncClient,
    login,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 200

    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_after_logout(
    client: AsyncClient,
    login,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/logout",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 204

    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_with_access_token(
    client: AsyncClient,
    login,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": tokens["access_token"],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_invalid_token(
    client: AsyncClient,
):
    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": "abc.def.ghi",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout_with_access_token(
    client: AsyncClient,
    login,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/logout",
        json={
            "refresh_token": tokens["access_token"],
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout_invalid_token(
    client: AsyncClient,
):
    response = await client.post(
        "/api/logout",
        json={
            "refresh_token": "abc.def.ghi",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_old_access_token_still_valid_after_refresh(
    client: AsyncClient,
    login,
):
    response = await login()
    tokens = response.get("body", [])

    response = await client.post(
        "/api/refresh",
        json={
            "refresh_token": tokens["refresh_token"],
        },
    )

    assert response.status_code == 200

    response = await client.get(
        "/api/me",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}",
        },
    )

    assert response.status_code == 200