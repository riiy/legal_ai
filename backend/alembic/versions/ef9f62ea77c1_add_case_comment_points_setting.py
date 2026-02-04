"""add_case_comment_points_setting

Revision ID: ef9f62ea77c1
Revises: 92e740189dd0
Create Date: 2026-02-04 13:46:51.605619

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from datetime import datetime, timezone


# revision identifiers, used by Alembic.
revision: str = 'ef9f62ea77c1'
down_revision: Union[str, Sequence[str], None] = '92e740189dd0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add case_comment_points setting to system_settings table."""
    # Insert the new setting
    op.execute(
        """
        INSERT INTO system_settings (key, value, type, description, is_active, created_at, updated_at)
        VALUES (
            'case_comment_points',
            '10',
            'int',
            'Points awarded to lawyers for first comment on a case',
            true,
            NOW(),
            NOW()
        )
        ON CONFLICT (key) DO NOTHING;
        """
    )


def downgrade() -> None:
    """Remove case_comment_points setting."""
    op.execute(
        """
        DELETE FROM system_settings WHERE key = 'case_comment_points';
        """
    )

