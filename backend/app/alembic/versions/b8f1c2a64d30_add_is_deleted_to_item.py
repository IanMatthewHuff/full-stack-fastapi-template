"""Add is_deleted to item

Revision ID: b8f1c2a64d30
Revises: fe56fa70289e
Create Date: 2026-12-08 00:00:00.000000

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "b8f1c2a64d30"
down_revision = "fe56fa70289e"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "item",
        sa.Column(
            "is_deleted", sa.Boolean(), server_default=sa.false(), nullable=False
        ),
    )
    op.alter_column("item", "is_deleted", server_default=None)


def downgrade():
    op.drop_column("item", "is_deleted")
