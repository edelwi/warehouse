from random import choice

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models
from app.enums.permission_code import PermissionCode


class PermissionFactory(SQLAlchemyFactory[models.Permission]):
    __model__ = models.Permission

    # code = Use(lambda: choice(list(PermissionCode)).value)
    code = Ignore()
    roles = Ignore()