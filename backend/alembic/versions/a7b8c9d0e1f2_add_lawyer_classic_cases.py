"""add lawyer classic cases table

Revision ID: a7b8c9d0e1f2
Revises: ef9f62ea77c1
Create Date: 2026-02-04 19:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a7b8c9d0e1f2'
down_revision: Union[str, None] = 'ef9f62ea77c1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'lawyer_classic_cases',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('lawyer_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('summary', sa.String(), nullable=False),
        sa.Column('case_type', sa.String(), nullable=False),
        sa.Column('client_demand', sa.String(), nullable=False),
        sa.Column('final_result', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['lawyer_id'], ['lawyers.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_lawyer_classic_cases_id'), 'lawyer_classic_cases', ['id'], unique=False)
    op.create_index(op.f('ix_lawyer_classic_cases_lawyer_id'), 'lawyer_classic_cases', ['lawyer_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_lawyer_classic_cases_lawyer_id'), table_name='lawyer_classic_cases')
    op.drop_index(op.f('ix_lawyer_classic_cases_id'), table_name='lawyer_classic_cases')
    op.drop_table('lawyer_classic_cases')
