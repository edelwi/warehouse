import pytest

from app.exceptions.common import WeakPasswordError
from app.services.password_policy import PasswordPolicy
from app.settings import PasswordPolicySettings


@pytest.fixture
def password_policy() -> PasswordPolicy:
    return PasswordPolicy(
        PasswordPolicySettings(
            min_length=8,
            max_length=64,
            require_lowercase=True,
            require_uppercase=True,
            require_digit=True,
            require_special=True,
            forbidden_passwords=["password", "qwerty", "12345678"],
        )
    )


def test_validate_accepts_strong_password(
    password_policy: PasswordPolicy,
):
    password_policy.validate("StrongP@ssw0rd")


def test_validate_rejects_too_short_password(
    password_policy: PasswordPolicy,
):
    with pytest.raises(WeakPasswordError) as exc:
        password_policy.validate("Aa1!")

    assert exc.value.detail == "Password does not satisfy policy"
    assert "Password must contain at least 8 characters." in exc.value.extra["errors"]


def test_validate_rejects_too_long_password(
    password_policy: PasswordPolicy,
):
    with pytest.raises(WeakPasswordError) as exc:
        password_policy.validate("Aa1!" + "x" * 100)

    assert exc.value.detail == "Password does not satisfy policy"
    assert "Password must contain at most 64 characters." in exc.value.extra["errors"]


def test_validate_requires_lowercase(
    password_policy: PasswordPolicy,
):
    with pytest.raises(WeakPasswordError) as exc:
        password_policy.validate("PASSWORD1!")

    assert exc.value.detail == "Password does not satisfy policy"
    assert "Password must contain a lowercase letter." in exc.value.extra["errors"]


def test_validate_requires_uppercase(
    password_policy: PasswordPolicy,
):
    with pytest.raises(WeakPasswordError) as exc:
        password_policy.validate("password1!")

    assert exc.value.detail == "Password does not satisfy policy"
    assert "Password must contain an uppercase letter." in exc.value.extra["errors"]


def test_validate_requires_digit(
    password_policy: PasswordPolicy,
):
    with pytest.raises(WeakPasswordError) as exc:
        password_policy.validate("Password!")

    assert exc.value.detail == "Password does not satisfy policy"
    assert "Password must contain a digit." in exc.value.extra["errors"]


def test_validate_requires_special_character(
    password_policy: PasswordPolicy,
):
    with pytest.raises(WeakPasswordError) as exc:
        password_policy.validate("Password1")

    assert exc.value.detail == "Password does not satisfy policy"
    assert "Password must contain a special character." in exc.value.extra["errors"]


def test_validate_rejects_forbidden_password_case_insensitive(
    password_policy: PasswordPolicy,
):
    with pytest.raises(WeakPasswordError) as exc:
        password_policy.validate("PaSsWoRd")

    assert exc.value.detail == "Password does not satisfy policy"
    assert "Password is forbidden." in exc.value.extra["errors"]


def test_validate_returns_all_errors(
    password_policy: PasswordPolicy,
):
    with pytest.raises(WeakPasswordError) as exc:
        password_policy.validate("abc")

    assert len(exc.value.extra["errors"]) >= 4

    assert exc.value.detail == "Password does not satisfy policy"
    assert any("at least" in error for error in exc.value.extra["errors"])
    assert any("uppercase" in error for error in exc.value.extra["errors"])
    assert any("digit" in error for error in exc.value.extra["errors"])
    assert any("special character" in error for error in exc.value.extra["errors"])


def test_validate_respects_disabled_rules():
    policy = PasswordPolicy(
        PasswordPolicySettings(
            min_length=1,
            max_length=100,
            require_lowercase=False,
            require_uppercase=False,
            require_digit=False,
            require_special=False,
            forbidden_passwords=[],
        )
    )

    policy.validate("abc")
