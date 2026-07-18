import random
from uuid import uuid4

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models
from app.enums.log_action import LogAction
from app.enums.log_entity import LogEntity
from tests.factories.user import UserFactory


class LogFactory(SQLAlchemyFactory[models.Log]):
    __model__ = models.Log

    description = Use(lambda: f"Description {uuid4().hex}")
    action =  Use(lambda: random.choice(list(LogAction)))
    # action = random.choice([x.value for x in LogAction])
    entity = Use(lambda: random.choice(list(LogEntity)))
    # entity = random.choice([x.value for x in LogEntity])
    entity_id = uuid4()
    details = Use(dict)
    # user = SubFactory(UserFactory)
    user = Ignore()