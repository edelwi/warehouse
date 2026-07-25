from __future__ import annotations

import argparse
import asyncio
from enum import StrEnum
from pathlib import Path

from app.resources.db import create_sa_engine, create_session, close_session, close_sa_engine

from app.services import PermissionsService, RolesService, UsersService, PasswordService, PasswordPolicy
from app.settings import PasswordPolicySettings
from app.settings.seeds import SeedSettings


class SeedCommand(StrEnum):
    ALL = "all"
    PERMISSIONS = "permissions"
    ROLES = "roles"
    ADMIN = "admin"
    OPERATOR = "operator"


def parse_args() -> tuple[Path, SeedCommand]:
    parser = argparse.ArgumentParser(
        prog="seed",
        description="Seed application data.",
    )

    parser.add_argument(
        "--env",
        type=Path,
        default=Path(".env.seed"),
        metavar="FILE",
        help="Seed environment file.",
    )

    parser.add_argument(
        "command",
        nargs="?",
        default=SeedCommand.ALL,
        choices=list(SeedCommand),
        type=SeedCommand,
        help="Seeder to run.",
    )

    args = parser.parse_args()

    return args.env, args.command


async def run(
    *,
    env_file: Path,
    command: SeedCommand,
) -> None:
    from app.seeds.service import SeedService

    settings = SeedSettings.from_file(env_file)

    engine = create_sa_engine()
    session = create_session(engine)

    try:
        permissions_service = PermissionsService(
            session=session,
            auto_commit=True,
        )

        roles_service = RolesService(
            session=session,
            auto_commit=True,
            permissions_service=permissions_service,
        )

        users_service = UsersService(
            session=session,
            auto_commit=True,
            roles_service=roles_service,
            password_service=PasswordService(),
            password_policy=PasswordPolicy(
                settings=PasswordPolicySettings()
            ),
        )

        seeder = SeedService(
            settings=settings,
            users_service=users_service,
            roles_service=roles_service,
            permissions_service=permissions_service,
        )

        match command:
            case SeedCommand.ALL:
                await seeder.seed_all()

            case SeedCommand.PERMISSIONS:
                await seeder.seed_permissions()

            case SeedCommand.ROLES:
                await seeder.seed_roles()

            case SeedCommand.ADMIN:
                await seeder.seed_admin()

            case SeedCommand.OPERATOR:
                await seeder.seed_operator()

    finally:
        await close_session(session)
        await close_sa_engine(engine)


def main() -> None:
    env_file, command = parse_args()
    asyncio.run(
        run(
            env_file=env_file,
            command=command,
        ),
    )


if __name__ == "__main__":
    main()

# python -m app.seeds.main
# python -m app.seeds.main all
# python -m app.seeds.main permissions
# python -m app.seeds.main roles
# python -m app.seeds.main admin
# python -m app.seeds.main --env .env.seed.dev
# uv run -m app.seeds.main --env app/settings/.env.seed
# uv run -m app.seeds.main permissions --env app/settings/.env.seed
# uv run -m app.seeds.main roles --env app/settings/.env.seed
# uv run -m app.seeds.main admin --env app/settings/.env.seed