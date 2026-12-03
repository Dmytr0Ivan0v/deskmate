"""add sent_at to attempts

Revision ID: 46b0b89670f9
Revises: 509690b0856b
Create Date: 2026-12-03 16:06:34.252398
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '46b0b89670f9'
down_revision: str | Sequence[str] | None = '509690b0856b'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column('attempts', sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column('attempts', 'sent_at')
