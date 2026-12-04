"""add decks and cards

Revision ID: 427706f9f1fd
Revises: 46b0b89670f9
Create Date: 2026-12-04 15:50:33.232762
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
revision: str = '427706f9f1fd'
down_revision: str | Sequence[str] | None = '46b0b89670f9'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table('decks',
    sa.Column('id', sa.Integer(), sa.Identity(always=True), nullable=False),
    sa.Column('school_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.Text(), nullable=False),
    sa.Column('level', sa.Text(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['school_id'], ['schools.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('school_id', 'name')
    )
    op.create_index(op.f('ix_decks_school_id'), 'decks', ['school_id'], unique=False)
    op.create_table('cards',
    sa.Column('id', sa.Integer(), sa.Identity(always=True), nullable=False),
    sa.Column('deck_id', sa.Integer(), nullable=False),
    sa.Column('number', sa.Integer(), nullable=False),
    sa.Column('term', sa.Text(), nullable=False),
    sa.Column('meaning', sa.Text(), nullable=False),
    sa.Column('translation', sa.Text(), nullable=True),
    sa.Column('audio', sa.Text(), nullable=True),
    sa.ForeignKeyConstraint(['deck_id'], ['decks.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('deck_id', 'number')
    )


def downgrade() -> None:
    op.drop_table('cards')
    op.drop_index(op.f('ix_decks_school_id'), table_name='decks')
    op.drop_table('decks')
