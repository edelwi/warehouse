from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class CardRepository(SQLAlchemyAsyncRepository[models.Card]):
    model_type = models.Card