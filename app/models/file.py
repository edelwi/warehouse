from uuid import UUID

from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm
import sqlalchemy as sa

from app.enums.product_file_kind import ProductFileKind

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.product import Product

class File(UUIDv7AuditBase):
    __tablename__ = "files"
    __table_args__ = (
        sa.UniqueConstraint(
            "product_id",
            "kind",
            "sort_order",
            name="uq_file_product_key",
        ),
    )
    product_id: orm.Mapped[UUID] = orm.mapped_column(
        sa.ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    product: orm.Mapped["Product"] = orm.relationship(
        back_populates="files",
    )

    kind: orm.Mapped[ProductFileKind] = orm.mapped_column(
        sa.Unicode(32),
        nullable=False,
    )

    object_path: orm.Mapped[str] = orm.mapped_column(
        sa.String(512),
        nullable=False,
        unique=True,
    )

    original_name: orm.Mapped[str] = orm.mapped_column(
        sa.String(255),
        nullable=False,
    )

    mime_type: orm.Mapped[str] = orm.mapped_column(
        sa.String(128),
        nullable=False,
    )

    size: orm.Mapped[int] = orm.mapped_column(
        sa.BigInteger,
        nullable=False,
    )

    sha256: orm.Mapped[str] = orm.mapped_column(
        sa.String(64),
        nullable=False,
    )

    sort_order: orm.Mapped[int] = orm.mapped_column(
        sa.Integer,
        nullable=False,
        default=0,
    )
