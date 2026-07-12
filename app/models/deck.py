
import sqlalchemy as sa
from advanced_alchemy.base import BigIntAuditBase
from sqlalchemy import orm

from app.models.card import Card


class Deck(BigIntAuditBase):
    __tablename__ = "decks"

    name: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False)
    description: orm.Mapped[str | None] = orm.mapped_column(sa.String, nullable=True)
    cards: orm.Mapped[list[Card]] = orm.relationship("Card", lazy="noload", uselist=True)
