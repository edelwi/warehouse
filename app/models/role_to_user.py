from uuid import UUID
import sqlalchemy as sa
from advanced_alchemy.base import DefaultBase
from sqlalchemy import orm

from app.models import METADATA


role_to_user_table = sa.Table(
    "role_to_user",
    METADATA,
    sa.Column("role_id", sa.ForeignKey("roles.id"), primary_key=True),
    sa.Column("user_id", sa.ForeignKey("users.id"), primary_key=True),
)