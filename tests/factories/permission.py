from random import choice

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory

from app import models
from app.enums.permission_code import PermissionCode
from sqlalchemy import select


class PermissionFactory(SQLAlchemyFactory[models.Permission]):
    __model__ = models.Permission

    # code = Use(lambda: choice(list(PermissionCode)).value)
    code = Ignore()
    roles = Ignore()

    @classmethod
    async def create_async(
            cls,
            **kwargs,
    ) -> models.Permission:
        code = kwargs["code"]

        result = await cls.__async_session__.execute(
            select(models.Permission).where(
                models.Permission.code == code,
            )
        )

        permission = result.scalar_one_or_none()

        if permission is not None:
            return permission

        return await super().create_async(**kwargs)