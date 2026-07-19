import random
from uuid import uuid4

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models
from app.enums.product_unit import ProductUnit


class ProductFactory(SQLAlchemyFactory[models.Product]):
    __model__ = models.Product

    sku = Use(lambda: f"{uuid4().hex}")
    barcode = Use(lambda: f"{uuid4().hex}")
    name = Use(lambda: f"Name {uuid4().hex}")
    description = Use(lambda: f"Description {uuid4().hex}")
    unit =  Use(lambda: random.choice(list(ProductUnit)))
    files = Ignore()
    is_active = True
