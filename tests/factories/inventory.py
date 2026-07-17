from decimal import Decimal

from polyfactory import Use
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models
from tests.factories.product import ProductFactory
from tests.factories.warehouse import WarehouseFactory


class InventoryFactory(SQLAlchemyFactory[models.Inventory]):
    __model__ = models.Inventory

    # warehouse = Use(WarehouseFactory)
    # product = Use(ProductFactory)

    quantity = Decimal("0")
    reserved = Decimal("0")