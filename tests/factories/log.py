from uuid import uuid4

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models
from tests.factories.user import UserFactory


class LogFactory(SQLAlchemyFactory[models.Log]):
    __model__ = models.Log

    description = Use(lambda: f"Description {uuid4().hex}")

    # user = SubFactory(UserFactory)
    user = Ignore()