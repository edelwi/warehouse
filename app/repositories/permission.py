from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class PermissionRepository(SQLAlchemyAsyncRepository[models.Permission]):
    model_type = models.Permission
