import re

from app.exceptions.common import WeakPasswordError
from app.settings import PasswordPolicySettings

_LOWER = re.compile(r"[a-z]")
_UPPER = re.compile(r"[A-Z]")
_DIGIT = re.compile(r"\d")
_SPECIAL = re.compile(r"[^\w\s]")

from collections.abc import Sequence

class PasswordPolicy:

    def __init__(self, settings: PasswordPolicySettings):
        self.settings = settings

    def validate(self, password: str) -> None:
        errors: list[str] = []

        if len(password) < self.settings.min_length:
            errors.append(
                f"Password must contain at least {self.settings.min_length} characters."
            )

        if len(password) > self.settings.max_length:
            errors.append(
                f"Password must contain at most {self.settings.max_length} characters."
            )

        if self.settings.require_lowercase and not _LOWER.search(password):
            errors.append("Password must contain a lowercase letter.")

        if self.settings.require_uppercase and not _UPPER.search(password):
            errors.append("Password must contain an uppercase letter.")

        if self.settings.require_digit and not _DIGIT.search(password):
            errors.append("Password must contain a digit.")

        if self.settings.require_special and not _SPECIAL.search(password):
            errors.append("Password must contain a special character.")

        if password.casefold() in {
            p.casefold()
            for p in self.settings.forbidden_passwords
        }:
            errors.append("Password is forbidden.")

        if errors:
            raise WeakPasswordError(errors)