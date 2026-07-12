from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class UserRepository(SQLAlchemyAsyncRepository[models.User]):
    model_type = models.User
