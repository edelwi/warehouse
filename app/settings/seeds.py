from pathlib import Path

from pydantic import EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class SeedSettings(BaseSettings):
    enabled: bool = True

    admin_email: EmailStr
    admin_password: str

    admin_first_name: str = "System"
    admin_last_name: str = "Administrator"

    update_admin_password: bool = False

    create_operator: bool = False

    operator_email: EmailStr | None = None
    operator_password: str | None = None

    operator_first_name: str = "System"
    operator_last_name: str = "Operator"

    model_config = SettingsConfigDict(
        env_prefix="SEED_",
        extra="ignore",
    )

    @classmethod
    def from_file(
        cls,
        env_file: str | Path = ".env.seed",
    ) -> "SeedSettings":
        return cls(
            _env_file=env_file,
        )