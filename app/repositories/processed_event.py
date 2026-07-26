from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class ProcessedEventRepository(SQLAlchemyAsyncRepository[models.ProcessedEvent]):
    model_type = models.ProcessedEvent
