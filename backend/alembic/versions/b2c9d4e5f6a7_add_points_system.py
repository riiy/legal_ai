"""Add points system tables

Revision ID: b2c9d4e5f6a7
Revises: 8f9a3e73b57a
Create Date: 2026-01-25 20:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b2c9d4e5f6a7'
down_revision: Union[str, Sequence[str], None] = '8f9a3e73b57a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add points system tables."""
    # 用户积分账户表
    op.create_table('user_point_accounts',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('balance', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_earned', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_spent', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_point_accounts_id'), 'user_point_accounts', ['id'], unique=False)
    op.create_index(op.f('ix_user_point_accounts_user_id'), 'user_point_accounts', ['user_id'], unique=True)

    # 律师积分账户表
    op.create_table('lawyer_point_accounts',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('lawyer_id', sa.String(), nullable=False),
        sa.Column('balance', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_earned', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_spent', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_recharged', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['lawyer_id'], ['lawyers.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_lawyer_point_accounts_id'), 'lawyer_point_accounts', ['id'], unique=False)
    op.create_index(op.f('ix_lawyer_point_accounts_lawyer_id'), 'lawyer_point_accounts', ['lawyer_id'], unique=True)

    # 积分交易记录表
    op.create_table('point_transactions',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('account_type', sa.String(), nullable=False),
        sa.Column('account_id', sa.String(), nullable=False),
        sa.Column('amount', sa.Integer(), nullable=False),
        sa.Column('balance_after', sa.Integer(), nullable=False),
        sa.Column('transaction_type', sa.String(), nullable=False),
        sa.Column('reference_id', sa.String(), nullable=True),
        sa.Column('description', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_point_transactions_id'), 'point_transactions', ['id'], unique=False)
    op.create_index(op.f('ix_point_transactions_account_id'), 'point_transactions', ['account_id'], unique=False)

    # 邀请码表
    op.create_table('invitation_codes',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('code', sa.String(), nullable=False),
        sa.Column('inviter_type', sa.String(), nullable=False),
        sa.Column('inviter_id', sa.String(), nullable=False),
        sa.Column('invitee_type', sa.String(), nullable=False),
        sa.Column('invitee_id', sa.String(), nullable=True),
        sa.Column('status', sa.String(), nullable=False, server_default='pending'),
        sa.Column('points_awarded', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_invitation_codes_id'), 'invitation_codes', ['id'], unique=False)
    op.create_index(op.f('ix_invitation_codes_code'), 'invitation_codes', ['code'], unique=True)
    op.create_index(op.f('ix_invitation_codes_inviter_id'), 'invitation_codes', ['inviter_id'], unique=False)

    # 每日打卡记录表
    op.create_table('daily_checkins',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('account_type', sa.String(), nullable=False),
        sa.Column('account_id', sa.String(), nullable=False),
        sa.Column('checkin_date', sa.Date(), nullable=False),
        sa.Column('points_awarded', sa.Integer(), nullable=False, server_default='10'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_daily_checkins_id'), 'daily_checkins', ['id'], unique=False)
    op.create_index(op.f('ix_daily_checkins_account_id'), 'daily_checkins', ['account_id'], unique=False)

    # 案件积分消耗记录表
    op.create_table('case_point_usages',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('case_id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('tokens_used', sa.Integer(), nullable=False),
        sa.Column('points_consumed', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['case_id'], ['cases.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_case_point_usages_id'), 'case_point_usages', ['id'], unique=False)
    op.create_index(op.f('ix_case_point_usages_case_id'), 'case_point_usages', ['case_id'], unique=False)
    op.create_index(op.f('ix_case_point_usages_user_id'), 'case_point_usages', ['user_id'], unique=False)

    # 律师案件访问记录表
    op.create_table('lawyer_case_accesses',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('lawyer_id', sa.String(), nullable=False),
        sa.Column('case_id', sa.String(), nullable=False),
        sa.Column('detail_unlocked', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('contact_unlocked', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('detail_points_paid', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('contact_points_paid', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['lawyer_id'], ['lawyers.id'], ),
        sa.ForeignKeyConstraint(['case_id'], ['cases.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_lawyer_case_accesses_id'), 'lawyer_case_accesses', ['id'], unique=False)
    op.create_index(op.f('ix_lawyer_case_accesses_lawyer_id'), 'lawyer_case_accesses', ['lawyer_id'], unique=False)
    op.create_index(op.f('ix_lawyer_case_accesses_case_id'), 'lawyer_case_accesses', ['case_id'], unique=False)

    # 在 cases 表中添加积分追踪字段
    op.add_column('cases', sa.Column('total_tokens_used', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('cases', sa.Column('total_points_cost', sa.Integer(), nullable=True, server_default='0'))


def downgrade() -> None:
    """Remove points system tables."""
    # 从 cases 表中删除积分追踪字段
    op.drop_column('cases', 'total_points_cost')
    op.drop_column('cases', 'total_tokens_used')

    # 删除律师案件访问记录表
    op.drop_index(op.f('ix_lawyer_case_accesses_case_id'), table_name='lawyer_case_accesses')
    op.drop_index(op.f('ix_lawyer_case_accesses_lawyer_id'), table_name='lawyer_case_accesses')
    op.drop_index(op.f('ix_lawyer_case_accesses_id'), table_name='lawyer_case_accesses')
    op.drop_table('lawyer_case_accesses')

    # 删除案件积分消耗记录表
    op.drop_index(op.f('ix_case_point_usages_user_id'), table_name='case_point_usages')
    op.drop_index(op.f('ix_case_point_usages_case_id'), table_name='case_point_usages')
    op.drop_index(op.f('ix_case_point_usages_id'), table_name='case_point_usages')
    op.drop_table('case_point_usages')

    # 删除每日打卡记录表
    op.drop_index(op.f('ix_daily_checkins_account_id'), table_name='daily_checkins')
    op.drop_index(op.f('ix_daily_checkins_id'), table_name='daily_checkins')
    op.drop_table('daily_checkins')

    # 删除邀请码表
    op.drop_index(op.f('ix_invitation_codes_inviter_id'), table_name='invitation_codes')
    op.drop_index(op.f('ix_invitation_codes_code'), table_name='invitation_codes')
    op.drop_index(op.f('ix_invitation_codes_id'), table_name='invitation_codes')
    op.drop_table('invitation_codes')

    # 删除积分交易记录表
    op.drop_index(op.f('ix_point_transactions_account_id'), table_name='point_transactions')
    op.drop_index(op.f('ix_point_transactions_id'), table_name='point_transactions')
    op.drop_table('point_transactions')

    # 删除律师积分账户表
    op.drop_index(op.f('ix_lawyer_point_accounts_lawyer_id'), table_name='lawyer_point_accounts')
    op.drop_index(op.f('ix_lawyer_point_accounts_id'), table_name='lawyer_point_accounts')
    op.drop_table('lawyer_point_accounts')

    # 删除用户积分账户表
    op.drop_index(op.f('ix_user_point_accounts_user_id'), table_name='user_point_accounts')
    op.drop_index(op.f('ix_user_point_accounts_id'), table_name='user_point_accounts')
    op.drop_table('user_point_accounts')
