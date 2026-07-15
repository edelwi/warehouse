from uuid import uuid4

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models


class RoleFactory(SQLAlchemyFactory[models.Role]):
    __model__ = models.Role

    name = Use(lambda: f"role_{uuid4().hex}")
    description = Use(lambda: f"Description {uuid4().hex}")

    permissions = Ignore()
    users = Ignore()
