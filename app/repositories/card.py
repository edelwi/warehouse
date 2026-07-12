from typing import Sequence

from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService

from app import models
from app.schemas import card

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

class CardsRepository(SQLAlchemyAsyncRepositoryService[models.Card]):
    class BaseRepository(SQLAlchemyAsyncRepository[models.Card]):
        model_type = models.Card

    repository_type = BaseRepository

    async def list_for_deck(self, deck_id: int) -> Sequence[models.Card]:
        return await self.get_many(models.Card.deck_id == deck_id)

    async def add_cards(self, deck_id: int, cards: list[card.CardCreate]) -> Sequence[models.Card]:
        return await self.create_many([models.Card(**card.model_dump(), deck_id=deck_id) for card in cards])

    async def upsert_cards(self, deck_id: int, cards: list[card.Card]) -> Sequence[models.Card]:
        return await self.upsert_many(
            [models.Card(**card.model_dump(exclude={"deck_id"}), deck_id=deck_id) for card in cards],
        )
