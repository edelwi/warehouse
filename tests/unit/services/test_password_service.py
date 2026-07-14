from app.services.password import PasswordService


def test_hash_returns_string(
    password_service: PasswordService,
):
    password_hash = password_service.hash(
        "secret-password",
    )

    assert isinstance(password_hash, str)
    assert password_hash


def test_hash_is_not_plain_password(
    password_service: PasswordService,
):
    password = "secret-password"

    password_hash = password_service.hash(
        password,
    )

    assert password_hash != password


def test_verify_correct_password(
    password_service: PasswordService,
):
    password = "secret-password"

    password_hash = password_service.hash(
        password,
    )

    assert password_service.verify(
        password,
        password_hash,
    )


def test_verify_wrong_password(
    password_service: PasswordService,
):
    password_hash = password_service.hash(
        "secret-password",
    )

    assert not password_service.verify(
        "wrong-password",
        password_hash,
    )


def test_hash_same_password_twice_produces_different_hashes(
    password_service: PasswordService,
):
    password = "secret-password"

    hash1 = password_service.hash(
        password,
    )

    hash2 = password_service.hash(
        password,
    )

    assert hash1 != hash2


def test_verify_invalid_hash_returns_false(
    password_service: PasswordService,
):
    assert not password_service.verify(
        "secret-password",
        "this-is-not-a-password-hash",
    )