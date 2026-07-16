import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm

from app.enums.product_unit import ProductUnit


class Product(UUIDv7AuditBase):
    __tablename__ = "products"

    sku: orm.Mapped[str] = orm.mapped_column(
        sa.Unicode(64), nullable=False, unique=True
    )
    barcode: orm.Mapped[str | None] = orm.mapped_column(sa.Unicode(64), nullable=True)
    name: orm.Mapped[str] = orm.mapped_column(sa.Unicode(255), nullable=False)
    description: orm.Mapped[str | None] = orm.mapped_column(
        sa.UnicodeText, nullable=True
    )
    unit: orm.Mapped[ProductUnit] = orm.mapped_column(sa.Unicode(64), nullable=False)
    internal_comment: orm.Mapped[str | None] = orm.mapped_column(
        sa.UnicodeText, nullable=True
    )
    image_path: orm.Mapped[str | None] = orm.mapped_column(
        sa.Unicode(512),
        nullable=True,
    )

    video_path: orm.Mapped[str | None] = orm.mapped_column(
        sa.Unicode(512),
        nullable=True,
    )
    is_active: orm.Mapped[bool] = orm.mapped_column(
        sa.Boolean,
        nullable=False,
        server_default=sa.true(),
    )
