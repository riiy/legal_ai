"""add_version_column_to_points_balances

Revision ID: c5b935455e89
Revises: 7a1a36c9d055
Create Date: 2026-02-03 15:55:56.046394

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c5b935455e89'
down_revision: Union[str, Sequence[str], None] = '7a1a36c9d055'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add version column to points balance tables for optimistic locking."""
    # Add version column to user_point_accounts table
    op.add_column('user_point_accounts', sa.Column('version', sa.Integer(), nullable=False, server_default='1'))
    
    # Add version column to lawyer_point_accounts table
    op.add_column('lawyer_point_accounts', sa.Column('version', sa.Integer(), nullable=False, server_default='1'))
    
    # Add database index on (user_id, version) for user_point_accounts
    op.create_index('ix_user_point_accounts_user_id_version', 'user_point_accounts', ['user_id', 'version'])
    
    # Add database index on (lawyer_id, version) for lawyer_point_accounts
    op.create_index('ix_lawyer_point_accounts_lawyer_id_version', 'lawyer_point_accounts', ['lawyer_id', 'version'])


def downgrade() -> None:
    """Remove version column from points balance tables."""
    # Drop indexes first
    op.drop_index('ix_lawyer_point_accounts_lawyer_id_version', table_name='lawyer_point_accounts')
    op.drop_index('ix_user_point_accounts_user_id_version', table_name='user_point_accounts')
    
    # Drop version columns
    op.drop_column('lawyer_point_accounts', 'version')
    op.drop_column('user_point_accounts', 'version')
