import uuid

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models
from app.services.password import PasswordService

_password_service = PasswordService()


class UserFactory(SQLAlchemyFactory[models.User]):
    __model__ = models.User

    first_name = "John"
    last_name = "Doe"

    email = Use(lambda: f"user-{__import__('uuid').uuid4()}@example.com")

    password_hash = Use(
        lambda: _password_service.hash("password"),
    )

    is_active = True
    is_verified = True

    roles = Ignore()