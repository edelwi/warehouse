import sqlalchemy as sa
from app.models import METADATA

role_to_permission_table = sa.Table(
    "role_to_permission",
    METADATA,
    sa.Column(
        "role_id",
        sa.ForeignKey("roles.id"),
        primary_key=True,
    ),
    sa.Column(
        "permission_id",
        sa.ForeignKey("permissions.id"),
        primary_key=True,
    ),
)