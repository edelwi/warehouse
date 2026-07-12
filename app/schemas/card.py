from pydantic import PositiveInt

from app.schemas import Base, Collection


class CardBase(Base):
    front: str
    back: str | None = None
    hint: str | None = None


class CardCreate(CardBase):
    pass


class Card(CardBase):
    id: PositiveInt
    deck_id: PositiveInt | None = None


class Cards(Collection[Card]):
    pass
