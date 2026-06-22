"""Add password column to systems table for MySQL-synced devices.

Revision ID: 008
Revises: 007
Create Date: 2026-06-22
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "008"
down_revision = "007"
branch_labels = None
depends_on = None


def _column_exists(table: str, column: str) -> bool:
    bind = op.get_bind()
    insp = inspect(bind)
    return any(c["name"] == column for c in insp.get_columns(table))


def upgrade() -> None:
    if not _column_exists("systems", "password"):
        with op.batch_alter_table("systems") as batch_op:
            batch_op.add_column(sa.Column("password", sa.String(), nullable=True))


def downgrade() -> None:
    if _column_exists("systems", "password"):
        with op.batch_alter_table("systems") as batch_op:
            batch_op.drop_column("password")
