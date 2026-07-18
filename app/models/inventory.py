from decimal import Decimal
from uuid import UUID

import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from pydantic import computed_field
from sqlalchemy import orm

from app.models import Warehouse
from app.models.product import Product


class Inventory(UUIDv7AuditBase):
    __tablename__ = "inventories"

    __table_args__ = (
        sa.UniqueConstraint(
            "warehouse_id",
            "product_id",
            name="uq_inventory_warehouse_product",
        ),
        sa.CheckConstraint(
            "quantity >= 0",
            name="ck_inventory_quantity_non_negative",
        ),
        sa.CheckConstraint(
            "reserved >= 0",
            name="ck_inventory_reserved_non_negative",
        ),
        sa.CheckConstraint(
            "reserved <= quantity",
            name="ck_inventory_reserved_lte_quantity",
        ),
    )

    warehouse_id: orm.Mapped[UUID] = orm.mapped_column(
        sa.ForeignKey(
            "warehouses.id",
            ondelete="RESTRICT",
        ),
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

    quantity: orm.Mapped[Decimal] = orm.mapped_column(
        sa.Numeric(18, 3),
        nullable=False,
    )

    reserved: orm.Mapped[Decimal] = orm.mapped_column(
        sa.Numeric(18, 3),
        nullable=False,
        server_default="0",
    )

    @computed_field
    @property
    def available(self) -> Decimal:
        return self.quantity - self.reserved