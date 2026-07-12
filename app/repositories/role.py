from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class RoleRepository(SQLAlchemyAsyncRepository[models.Role]):
    model_type = models.Role
