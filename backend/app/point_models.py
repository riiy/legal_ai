"""
积分系统数据模型

包含用户/律师积分账户、交易记录、邀请码、打卡记录等模型
"""

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Date, Float, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import uuid


def generate_uuid():
    return str(uuid.uuid4())


def generate_invitation_code():
    """生成8位邀请码"""
    return uuid.uuid4().hex[:8].upper()


class UserPointAccount(Base):
    """用户积分账户"""
    __tablename__ = "user_point_accounts"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False, index=True)
    balance = Column(Integer, default=0, nullable=False)  # 当前余额
    total_earned = Column(Integer, default=0, nullable=False)  # 累计获得
    total_spent = Column(Integer, default=0, nullable=False)  # 累计消耗
    version = Column(Integer, default=1, nullable=False)  # 版本号用于乐观锁
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", backref="point_account")
    
    __table_args__ = (
        CheckConstraint('balance >= 0', name='ck_user_point_accounts_positive_balance'),
    )


class LawyerPointAccount(Base):
    """律师积分账户"""
    __tablename__ = "lawyer_point_accounts"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    lawyer_id = Column(String, ForeignKey("lawyers.id"), unique=True, nullable=False, index=True)
    balance = Column(Integer, default=0, nullable=False)  # 当前余额
    total_earned = Column(Integer, default=0, nullable=False)  # 累计获得
    total_spent = Column(Integer, default=0, nullable=False)  # 累计消耗
    total_recharged = Column(Integer, default=0, nullable=False)  # 累计充值金额（元）
    version = Column(Integer, default=1, nullable=False)  # 版本号用于乐观锁
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    lawyer = relationship("Lawyer", backref="point_account")
    
    __table_args__ = (
        CheckConstraint('balance >= 0', name='ck_lawyer_point_accounts_positive_balance'),
    )


class PointTransaction(Base):
    """积分交易记录"""
    __tablename__ = "point_transactions"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    account_type = Column(String, nullable=False)  # 'user' | 'lawyer'
    account_id = Column(String, nullable=False, index=True)  # user_id 或 lawyer_id
    amount = Column(Integer, nullable=False)  # 正数收入，负数支出
    balance_before = Column(Integer, nullable=False)  # 交易前余额
    balance_after = Column(Integer, nullable=False)  # 交易后余额
    transaction_type = Column(String, nullable=False)  # register/invite/checkin/case_chat/case_view/recharge
    reference_id = Column(String, nullable=True)  # 关联ID（案件ID、邀请码等）
    description = Column(String, nullable=False)
    operation_id = Column(String(255), nullable=True, unique=True, index=True)  # 操作ID用于追踪和去重
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class InvitationCode(Base):
    """邀请码"""
    __tablename__ = "invitation_codes"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    code = Column(String, unique=True, nullable=False, index=True, default=generate_invitation_code)
    inviter_type = Column(String, nullable=False)  # 'user' | 'lawyer'
    inviter_id = Column(String, nullable=False, index=True)
    # invitee_type removed or ignored in new logic - we'll keep it for DB compatibility but relax checks
    # For one code per user, we will reuse this record
    invitee_type = Column(String, nullable=True)  # Deprecated in logic, keeping for schema
    status = Column(String, default="active", nullable=False)  # 'active'
    points_awarded = Column(Integer, default=0)  # Deprecated, depends on usage type
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # used_at removed

class InvitationUsage(Base):
    """邀请码使用记录"""
    __tablename__ = "invitation_usages"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    invitation_code = Column(String, ForeignKey("invitation_codes.code"), nullable=False, index=True)
    invitee_type = Column(String, nullable=False)  # 'user' | 'lawyer'
    invitee_id = Column(String, nullable=False)
    points_awarded = Column(Integer, default=0)
    used_at = Column(DateTime(timezone=True), server_default=func.now())


class DailyCheckin(Base):
    """每日打卡记录"""
    __tablename__ = "daily_checkins"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    account_type = Column(String, nullable=False)  # 'user' | 'lawyer'
    account_id = Column(String, nullable=False, index=True)
    checkin_date = Column(Date, nullable=False)
    points_awarded = Column(Integer, default=10, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 确保每天只能打卡一次
    __table_args__ = (
        UniqueConstraint('account_type', 'account_id', 'checkin_date', name='uq_daily_checkin'),
    )


class CasePointUsage(Base):
    """案件积分消耗记录"""
    __tablename__ = "case_point_usages"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    case_id = Column(String, ForeignKey("cases.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    tokens_used = Column(Integer, nullable=False)  # 使用的token数
    points_consumed = Column(Integer, nullable=False)  # 消耗的积分
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class LawyerCaseAccess(Base):
    """律师案件访问记录"""
    __tablename__ = "lawyer_case_accesses"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    lawyer_id = Column(String, ForeignKey("lawyers.id"), nullable=False, index=True)
    case_id = Column(String, ForeignKey("cases.id"), nullable=False, index=True)
    detail_unlocked = Column(Boolean, default=False)  # 是否已解锁详情
    contact_unlocked = Column(Boolean, default=False)  # 是否已解锁联系方式
    detail_points_paid = Column(Integer, default=0)  # 解锁详情支付的积分
    contact_points_paid = Column(Integer, default=0)  # 解锁联系方式支付的积分
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    lawyer = relationship("Lawyer", backref="case_accesses")
    case = relationship("Case", backref="lawyer_accesses")
