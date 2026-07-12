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
)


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
    roles_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=RolesService,
        kwargs={"auto_commit": True, "session": session},
    )
    users_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=UsersService,
        kwargs={
            "auto_commit": True,
            "session": session,
            "roles_repository": RoleRepository,
            "password_service": PasswordService,
        },
    )
    logs_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=LogsService,
        kwargs={"auto_commit": True, "session": session},
    )
