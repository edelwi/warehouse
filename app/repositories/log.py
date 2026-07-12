from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class LogRepository(SQLAlchemyAsyncRepository[models.Log]):
    model_type = models.Log
