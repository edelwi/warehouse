import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm


class Warehouse(UUIDv7AuditBase):
    __tablename__ = "warehouses"

    code: orm.Mapped[str] = orm.mapped_column(
        sa.String(32),
        nullable=False,
        unique=True,
    )

    name: orm.Mapped[str] = orm.mapped_column(
        sa.Unicode(255),
        nullable=False,
    )

    description: orm.Mapped[str | None] = orm.mapped_column(
        sa.UnicodeText,
        nullable=True,
    )

    is_active: orm.Mapped[bool] = orm.mapped_column(
        sa.Boolean,
        nullable=False,
        server_default=sa.true(),
    )
