from uuid import uuid4

from polyfactory import Use
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models


class PermissionFactory(SQLAlchemyFactory[models.Permission]):
    __model__ = models.Permission

    code = Use(lambda: f"permission_{uuid4().hex}")
    description = Use(lambda: f"Description {uuid4().hex}")