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
from .warehouse import Warehouse
from .inventory import Inventory
from .product import Product
from .stock_movement import StockMovement
from .file import File
from .outbox import Outbox
from .processed_event import ProcessedEvent
