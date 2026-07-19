from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class FileRepository(SQLAlchemyAsyncRepository[models.File]):
    model_type = models.File
