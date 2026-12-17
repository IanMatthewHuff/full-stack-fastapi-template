"""Add last_login_at to User.

Revision ID: fd41a74d6cb0
Revises: fe56fa70289e
"""

import sqlalchemy as sa
from alembic import op

revision = "fd41a74d6cb0"
down_revision = "fe56fa70289e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "user", sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("user", "last_login_at")
