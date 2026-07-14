from modern_di import Group, Scope, providers

from app.repositories.role import RoleRepository
from app.resources.db import (
    close_sa_engine,
    close_session,
    create_sa_engine,
    create_session,
)
from app.services import (
    CardsService,
    DecksService,
    RolesService,
    UsersService,
    LogsService,
    PasswordService,
    JwtService, TokenHasher, AuthService,
)
from app.services.clock import Clock
from app.services.password_policy import PasswordPolicy
from app.services.refresh_token import RefreshTokensService
from app.settings import settings


class Dependencies(Group):
    database_engine = providers.Factory(
        creator=create_sa_engine,
        cache_settings=providers.CacheSettings(finalizer=close_sa_engine),
    )
    session = providers.Factory(
        scope=Scope.REQUEST,
        creator=create_session,
        cache_settings=providers.CacheSettings(finalizer=close_session),
    )

    decks_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=DecksService,
        kwargs={"auto_commit": True, "session": session},
    )
    cards_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=CardsService,
        kwargs={"auto_commit": True, "session": session},
    )
    password_service = providers.Factory(
        creator=PasswordService,
    )
    roles_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=RolesService,
        kwargs={
            "session": session,
            "auto_commit": True,
        },
    )
    users_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=UsersService,
        kwargs={
            "auto_commit": True,
            "session": session,
            # "roles_repository": RoleRepository,
            "roles_service": RolesService,
            "password_service": password_service,
            "password_policy": PasswordPolicy,
        },
    )
    logs_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=LogsService,
        kwargs={"auto_commit": True, "session": session},
    )
    clock = providers.Factory(
        creator=Clock,
    )
    jwt_service = providers.Factory(
        creator=JwtService,
        kwargs={
            "settings": settings,
            "clock": clock,
        },
    )
    token_hasher = providers.Factory(
        creator=TokenHasher,
    )

    refresh_tokens_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=RefreshTokensService,
        kwargs={
            "session": session,
            "auto_commit": True,
            "clock": clock,
            "token_hasher": token_hasher,
        },
    )
    auth_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=AuthService,
        kwargs={
            "users_service": users_service,
            "refresh_tokens_service": refresh_tokens_service,
            "password_service": password_service,
            "jwt_service": jwt_service,
        },
    )