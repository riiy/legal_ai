"""add_operation_id_and_balance_snapshots_to_transactions

Revision ID: 5e69adeb8b84
Revises: c5b935455e89
Create Date: 2026-02-03 15:57:01.589830

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5e69adeb8b84'
down_revision: Union[str, Sequence[str], None] = 'c5b935455e89'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add operation_id and balance snapshots to points_transactions table."""
    # Add operation_id column for tracking operations
    op.add_column('point_transactions', sa.Column('operation_id', sa.String(36), nullable=True))
    
    # Add balance_before column to track balance before transaction
    op.add_column('point_transactions', sa.Column('balance_before', sa.Integer(), nullable=True))
    
    # Create database index on operation_id for duplicate detection
    op.create_index('ix_point_transactions_operation_id', 'point_transactions', ['operation_id'])


def downgrade() -> None:
    """Remove operation_id and balance snapshots from points_transactions table."""
    # Drop index first
    op.drop_index('ix_point_transactions_operation_id', table_name='point_transactions')
    
    # Drop columns
    op.drop_column('point_transactions', 'balance_before')
    op.drop_column('point_transactions', 'operation_id')
