import typing

from advanced_alchemy.base import orm_registry
from sqlalchemy import orm

METADATA: typing.Final = orm_registry.metadata
orm.DeclarativeBase.metadata = METADATA

from .role import Role
from .user import User
from .log import Log
from .permission import Permission
from .refresh_token import RefreshToken
