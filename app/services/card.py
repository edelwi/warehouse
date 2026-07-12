from typing import Sequence
from typing import TYPE_CHECKING

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService

from app import models
from app.repositories.card import CardRepository
from app.schemas import card

if TYPE_CHECKING:
    pass


class CardsService(SQLAlchemyAsyncRepositoryService[models.Card]):
    repository_type = CardRepository

    async def list_for_deck(self, deck_id: int) -> Sequence[models.Card]:
        return await self.get_many(models.Card.deck_id == deck_id)

    async def add_cards(
        self, deck_id: int, cards: list[card.CardCreate]
    ) -> Sequence[models.Card]:
        return await self.create_many(
            [models.Card(**card.model_dump(), deck_id=deck_id) for card in cards]
        )

    async def upsert_cards(
        self, deck_id: int, cards: list[card.Card]
    ) -> Sequence[models.Card]:
        return await self.upsert_many(
            [
                models.Card(**card.model_dump(exclude={"deck_id"}), deck_id=deck_id)
                for card in cards
            ],
        )
