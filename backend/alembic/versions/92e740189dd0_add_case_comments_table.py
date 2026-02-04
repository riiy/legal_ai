"""add case_comments table

Revision ID: 92e740189dd0
Revises: 45b61928bfca
Create Date: 2026-02-04 12:15:43.435408

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '92e740189dd0'
down_revision: Union[str, Sequence[str], None] = '45b61928bfca'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'case_comments',
        sa.Column('id', sa.String(), primary_key=True, index=True),
        sa.Column('case_id', sa.String(), sa.ForeignKey('cases.id'), nullable=False, index=True),
        sa.Column('lawyer_id', sa.String(), sa.ForeignKey('lawyers.id'), nullable=True, index=True),
        sa.Column('user_id', sa.String(), sa.ForeignKey('users.id'), nullable=True, index=True),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('is_lawyer_comment', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('case_comments')
