from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app import models
from app.exceptions.auth import RefreshTokenNotFound, RefreshTokenRevoked, RefreshTokenExpired, InvalidRefreshToken
from app.services import JwtService, RefreshTokensService
from tests.factories.refresh_token import RefreshTokenFactory
from tests.factories.user import UserFactory


async def test_issue_creates_refresh_token(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
        db_session: AsyncSession,
):
    # Arrange
    user = await UserFactory.create_async()


    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    # Act
    token = await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    # Assert
    assert token.id is not None
    assert token.user_id == user.id
    assert token.jti == issued.payload.jti
    assert token.expires_at == issued.payload.exp

    assert token.revoked_at is None

    assert token.token_hash != issued.token

    assert (
        token.token_hash
        == refresh_tokens_service.token_hasher.hash(
            issued.token,
        )
    )


async def test_get_by_jti_returns_token(
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    token = await RefreshTokenFactory.create_async(
        user=user,
    )

    found = await refresh_tokens_service.get_by_jti(token.jti)

    assert found is not None
    assert found.id == token.id


async def test_get_by_jti_returns_none(
    refresh_tokens_service: RefreshTokensService,
):
    found = await refresh_tokens_service.get_by_jti(uuid4())

    assert found is None


async def test_verify_returns_refresh_token(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    created = await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    verified = await refresh_tokens_service.verify(
        token=issued,
    )

    assert verified.id == created.id


async def test_verify_raises_refresh_token_not_found(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
):
    issued = jwt_service.create_refresh_token(
        user_id=uuid4(),
    )

    with pytest.raises(RefreshTokenNotFound):
        await refresh_tokens_service.verify(
            token=issued,
        )


async def test_verify_raises_refresh_token_revoked(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    token = await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    await refresh_tokens_service.revoke(token)

    with pytest.raises(RefreshTokenRevoked):
        await refresh_tokens_service.verify(
            token=issued,
        )


async def test_verify_raises_refresh_token_expired(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    monkeypatch,
    set_async_session_in_base_sqlalchemy_factory,
):
    from datetime import timedelta

    user = await UserFactory.create_async()

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    future = issued.payload.exp + timedelta(seconds=1)

    monkeypatch.setattr(
        refresh_tokens_service.clock,
        "now",
        lambda: future,
    )

    with pytest.raises(RefreshTokenExpired):
        await refresh_tokens_service.verify(
            token=issued,
        )


async def test_verify_raises_invalid_refresh_token(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    token = await refresh_tokens_service.issue(
        user_id=user.id,
        token=issued,
    )

    token.token_hash = "invalid"

    await refresh_tokens_service.repository.update(
        token,
        attribute_names={"token_hash"},
    )

    with pytest.raises(InvalidRefreshToken):
        await refresh_tokens_service.verify(
            token=issued,
        )


async def test_revoke_sets_revoked_at(
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    token = await RefreshTokenFactory.create_async(
        user=user,
    )

    assert token.revoked_at is None

    await refresh_tokens_service.revoke(token)

    assert token.revoked_at is not None


async def test_revoke_is_idempotent(
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    token = await RefreshTokenFactory.create_async(
        user=user,
    )

    await refresh_tokens_service.revoke(token)

    revoked_at = token.revoked_at

    await refresh_tokens_service.revoke(token)

    assert token.revoked_at == revoked_at


async def test_revoke_by_jti(
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    token = await RefreshTokenFactory.create_async(
        user=user,
    )

    await refresh_tokens_service.revoke_by_jti(
        token.jti,
    )

    refreshed = await refresh_tokens_service.get(token.id)

    assert refreshed.revoked_at is not None


async def test_revoke_by_jti_unknown_token(
    refresh_tokens_service: RefreshTokensService,
):
    await refresh_tokens_service.revoke_by_jti(
        uuid4(),
    )


async def test_revoke_all(
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    t1 = await RefreshTokenFactory.create_async(
        user=user,
    )

    t2 = await RefreshTokenFactory.create_async(
        user=user,
    )

    count = await refresh_tokens_service.revoke_all(
        user.id,
    )

    assert count == 2

    assert (await refresh_tokens_service.get(t1.id)).revoked_at is not None
    assert (await refresh_tokens_service.get(t2.id)).revoked_at is not None


async def test_delete_expired(
    refresh_tokens_service: RefreshTokensService,
    monkeypatch,
    set_async_session_in_base_sqlalchemy_factory,
):
    from datetime import timedelta

    user = await UserFactory.create_async()
    expired = await RefreshTokenFactory.create_async(
        user=user
    )

    monkeypatch.setattr(
        refresh_tokens_service.clock,
        "now",
        lambda: expired.expires_at + timedelta(seconds=1),
    )

    count = await refresh_tokens_service.delete_expired()

    assert count == 1

    assert await refresh_tokens_service.get_one_or_none(
        models.RefreshToken.id == expired.id,
    ) is None


async def test_rotate(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    old_issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    old = await refresh_tokens_service.issue(
        user_id=user.id,
        token=old_issued,
    )

    new_issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    new = await refresh_tokens_service.rotate(
        old_token=old,
        user_id=user.id,
        token=new_issued,
    )

    assert old.revoked_at is not None
    assert new.id != old.id
    assert new.jti == new_issued.payload.jti
    assert new.user_id == user.id
    assert new.token_hash != old.token_hash
    assert old.jti != new.jti
    assert new.expires_at == new_issued.payload.exp


async def test_revoke_all_does_not_revoke_other_users_tokens(
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user1 = await UserFactory.create_async()
    user2 = await UserFactory.create_async()

    token1 = await RefreshTokenFactory.create_async(user=user1)
    token2 = await RefreshTokenFactory.create_async(user=user2)

    count = await refresh_tokens_service.revoke_all(user1.id)

    assert count == 1

    token1 = await refresh_tokens_service.get(token1.id)
    token2 = await refresh_tokens_service.get(token2.id)

    assert token1.revoked_at is not None
    assert token2.revoked_at is None


async def test_revoke_all_skips_already_revoked_tokens(
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    revoked = await RefreshTokenFactory.create_async(
        user=user,
        revoked_at=refresh_tokens_service.clock.now(),
    )

    active = await RefreshTokenFactory.create_async(
        user=user,
    )

    count = await refresh_tokens_service.revoke_all(user.id)

    assert count == 1

    revoked = await refresh_tokens_service.get(revoked.id)
    active = await refresh_tokens_service.get(active.id)

    assert revoked.revoked_at is not None
    assert active.revoked_at is not None


async def test_delete_expired_keeps_valid_tokens(
    refresh_tokens_service: RefreshTokensService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    token = await RefreshTokenFactory.create_async(
        user=user,
    )

    count = await refresh_tokens_service.delete_expired()

    assert count == 0

    assert await refresh_tokens_service.get(token.id) is not None


async def test_rotate_revokes_old_token(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    old_issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    old = await refresh_tokens_service.issue(
        user_id=user.id,
        token=old_issued,
    )

    new_issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    await refresh_tokens_service.rotate(
        old_token=old,
        user_id=user.id,
        token=new_issued,
    )

    old = await refresh_tokens_service.get(old.id)

    assert old.revoked_at is not None


async def test_rotate_copies_expiration_from_new_token(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    old = await refresh_tokens_service.issue(
        user_id=user.id,
        token=jwt_service.create_refresh_token(user_id=user.id),
    )

    new_issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    new = await refresh_tokens_service.rotate(
        old_token=old,
        user_id=user.id,
        token=new_issued,
    )

    assert new.expires_at == new_issued.payload.exp


async def test_rotate_stores_hash_of_new_token(
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    old = await refresh_tokens_service.issue(
        user_id=user.id,
        token=jwt_service.create_refresh_token(user_id=user.id),
    )

    new_issued = jwt_service.create_refresh_token(
        user_id=user.id,
    )

    new = await refresh_tokens_service.rotate(
        old_token=old,
        user_id=user.id,
        token=new_issued,
    )

    assert new.token_hash == refresh_tokens_service.token_hasher.hash(
        new_issued.token,
    )