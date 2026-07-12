import typing

from advanced_alchemy.base import orm_registry
from sqlalchemy import orm

METADATA: typing.Final = orm_registry.metadata
orm.DeclarativeBase.metadata = METADATA

from .card import Card
from .deck import Deck
from .role import Role
from .user import User
from .role_to_user import role_to_user_table
from .log import Log
