from uuid import uuid4

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models


class FileFactory(SQLAlchemyFactory[models.File]):
    __model__ = models.File

