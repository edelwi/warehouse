from decimal import Decimal
from uuid import UUID

import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm

from app.enums.stock_movement_operation import StockMovementOperation
from app.models import Warehouse
from app.models.product import Product
from app.models.user import User


class StockMovement(UUIDv7AuditBase):
    __tablename__ = "stock_movements"
    __table_args__ = (
        sa.CheckConstraint(
            "quantity > 0",
            name="ck_stock_movement_quantity_positive",
        ),
        sa.Index(
            "ix_stock_movements_product_created_at",
            "product_id",
            "created_at",
        ),
        sa.Index(
            "ix_stock_movements_warehouse_created_at",
            "warehouse_id",
            "created_at",
        ),
    )

    warehouse_id: orm.Mapped[UUID] = orm.mapped_column(
        sa.ForeignKey("warehouses.id", ondelete="RESTRICT"),
        nullable=False,
    )

    warehouse: orm.Mapped[Warehouse] = orm.relationship(
        lazy="raise",
    )

    product_id: orm.Mapped[UUID] = orm.mapped_column(
        sa.ForeignKey(
            "products.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    product: orm.Mapped[Product] = orm.relationship(
        lazy="raise",
    )
    operation: orm.Mapped[StockMovementOperation] = orm.mapped_column(
        sa.Unicode(32), nullable=False
    )
    quantity: orm.Mapped[Decimal] = orm.mapped_column(
        sa.Numeric(18, 3),
        nullable=False,
    )

    comment: orm.Mapped[str | None] = orm.mapped_column(sa.UnicodeText, nullable=True)

    created_by: orm.Mapped[UUID] = orm.mapped_column(
        sa.ForeignKey(
            "users.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    created_by_user: orm.Mapped["User"] = orm.relationship(
        lazy="raise",
    )
