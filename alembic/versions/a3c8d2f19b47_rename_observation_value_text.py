"""Rename the observation text value column.

Revision ID: a3c8d2f19b47
Revises: 8cad1ea89c4b
Create Date: 2026-12-21
"""
from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "a3c8d2f19b47"
down_revision: Union[str, Sequence[str], None] = "8cad1ea89c4b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "monitor_observations",
        "value_text",
        new_column_name="value",
        existing_type=sa.Text(),
        existing_nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "monitor_observations",
        "value",
        new_column_name="value_text",
        existing_type=sa.Text(),
        existing_nullable=True,
    )
