from uuid import uuid4

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models


class WarehouseFactory(SQLAlchemyFactory[models.Warehouse]):
    __model__ = models.Warehouse

    code = Use(lambda: f"{uuid4().hex}")
    name = Use(lambda: f"Name {uuid4().hex}")
    description = Use(lambda: f"Description {uuid4().hex}")
    is_active = True
