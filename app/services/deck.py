from typing import TYPE_CHECKING

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm

from app.models import deck
from app.repositories.deck import DeckRepository

if TYPE_CHECKING:
    pass


class DecksService(SQLAlchemyAsyncRepositoryService[deck.Deck]):

    repository_type = DeckRepository

    async def fetch_with_cards(self, deck_id: int) -> deck.Deck:
        return await self.get_one(
            deck.Deck.id == deck_id,
            load=[orm.selectinload(deck.Deck.cards)],
        )
