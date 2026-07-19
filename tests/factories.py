from polyfactory.factories.pydantic_factory import ModelFactory
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models, schemas




#
# class RoleModelFactory(ModelFactory[models.Role]):
#     __set_association_proxy__ = False
#     __set_relationships__ = False
#     __check_model__ = False
#     id = None
