from pydantic import PositiveInt

from app.schemas import Base, Collection
from app.schemas.card import Card


class DeckBase(Base):
    name: str
    description: str | None = None


class DeckCreate(DeckBase):
    pass


class Deck(DeckBase):
    """Light deck view for lists and writes; cards are not loaded."""

    id: PositiveInt


class DeckWithCards(Deck):
    """Deck detail view; cards are eager-loaded (selectinload) and always present."""

    cards: list[Card]


class Decks(Collection[Deck]):
    pass
