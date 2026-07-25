from datetime import datetime
from uuid import UUID
import sqlalchemy as sa
from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class OutboxRepository(SQLAlchemyAsyncRepository[models.Outbox]):
    model_type = models.Outbox

    async def mark_published(
            self,
            *,
            outbox_id: UUID,
            published_at: datetime,
    ) -> None:
        await self.session.execute(
            sa.update(models.Outbox)
            .where(models.Outbox.id == outbox_id)
            .values(published_at=published_at, published=True)
        )