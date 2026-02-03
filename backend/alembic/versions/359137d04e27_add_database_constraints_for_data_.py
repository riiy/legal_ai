"""add_database_constraints_for_data_integrity

Revision ID: 359137d04e27
Revises: 5e69adeb8b84
Create Date: 2026-02-03 15:58:01.614590

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '359137d04e27'
down_revision: Union[str, Sequence[str], None] = '5e69adeb8b84'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add database constraints for data integrity."""
    # Add check constraint to prevent negative balances in user_point_accounts
    op.create_check_constraint(
        'ck_user_point_accounts_positive_balance',
        'user_point_accounts',
        'balance >= 0'
    )
    
    # Add check constraint to prevent negative balances in lawyer_point_accounts
    op.create_check_constraint(
        'ck_lawyer_point_accounts_positive_balance',
        'lawyer_point_accounts',
        'balance >= 0'
    )
    
    # Add unique constraint on operation_id in point_transactions (when not null)
    # Note: We use a partial unique index for nullable columns
    op.execute("""
        CREATE UNIQUE INDEX ix_point_transactions_operation_id_unique 
        ON point_transactions (operation_id) 
        WHERE operation_id IS NOT NULL
    """)


def downgrade() -> None:
    """Remove database constraints for data integrity."""
    # Drop unique index on operation_id
    op.drop_index('ix_point_transactions_operation_id_unique', table_name='point_transactions')
    
    # Drop check constraints
    op.drop_constraint('ck_lawyer_point_accounts_positive_balance', 'lawyer_point_accounts', type_='check')
    op.drop_constraint('ck_user_point_accounts_positive_balance', 'user_point_accounts', type_='check')
