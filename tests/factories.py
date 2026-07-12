from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models, schemas
from app.models import deck
from app.schemas import card


class DeckModelFactory(SQLAlchemyFactory[deck.Deck]):
    __set_association_proxy__ = False
    __set_relationships__ = False
    __check_model__ = False
    id = None


class CardModelFactory(SQLAlchemyFactory[models.Card]):
    __set_association_proxy__ = False
    __set_relationships__ = False
    __check_model__ = False
    id = None


class CardCreateSchemaFactory(ModelFactory[card.CardCreate]):
    __set_association_proxy__ = False
    __set_relationships__ = False
    __check_model__ = False


class RoleModelFactory(ModelFactory[models.Role]):
    __set_association_proxy__ = False
    __set_relationships__ = False
    __check_model__ = False
    id = None
