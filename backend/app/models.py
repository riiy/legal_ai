
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, JSON, Float, Date, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from app.database import Base, generate_uuid
import uuid 

# generate_uuid was defined in line 17.

# Try to import pgvector, but make it optional for testing
try:
    from pgvector.sqlalchemy import Vector
    PGVECTOR_AVAILABLE = True
except ImportError:
    Vector = None
    PGVECTOR_AVAILABLE = False


class IPRateLimit(Base):
    __tablename__ = "ip_rate_limits"

    ip = Column(String, primary_key=True, index=True)
    request_count = Column(Integer, default=0)
    last_request_date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Email Verification Fields
    is_email_verified = Column(Boolean, default=False)
    email_verification_code = Column(String, nullable=True)
    email_verification_expires_at = Column(DateTime(timezone=True), nullable=True)
    last_verification_sent_at = Column(DateTime(timezone=True), nullable=True)

    cases = relationship("Case", back_populates="user")

class Lawyer(Base):
    __tablename__ = "lawyers"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    law_firm = Column(String, nullable=False)
    license_number = Column(String, nullable=False)
    specialties = Column(JSON().with_variant(JSONB, "postgresql"), nullable=False)
    phone = Column(String, nullable=False)
    verified = Column(Boolean, default=False, index=True)
    rating = Column(Float, default=0.0, index=True)
    review_count = Column(Integer, default=0)
    case_count = Column(Integer, default=0)
    experience = Column(Integer, default=0)
    win_rate = Column(Float, default=0.0, index=True)
    location = Column(String, nullable=True, index=True)
    introduction = Column(String, nullable=True)
    tags = Column(JSON().with_variant(JSONB, "postgresql"), default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now(), index=True)

    # Email Verification Fields
    is_email_verified = Column(Boolean, default=False)
    email_verification_code = Column(String, nullable=True)
    email_verification_expires_at = Column(DateTime(timezone=True), nullable=True)
    last_verification_sent_at = Column(DateTime(timezone=True), nullable=True)

    classic_cases = relationship("LawyerClassicCase", back_populates="lawyer")

class Case(Base):
    __tablename__ = "cases"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    conversation = Column(JSON, default=list)
    evidence = Column(JSON, default=list)
    evidence_checklist = Column(JSON, default=list)
    analysis = Column(JSON, nullable=True)
    status = Column(String, default="draft")
    total_tokens_used = Column(Integer, default=0)  # 案件总token消耗
    total_points_cost = Column(Integer, default=0)  # 案件总积分消耗
    win_rate = Column(Integer, nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", back_populates="cases")
    comments = relationship("CaseComment", back_populates="case")

class Admin(Base):
    __tablename__ = "admins"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

class EmailLog(Base):
    __tablename__ = "email_logs"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    recipient = Column(String, nullable=False, index=True)
    subject = Column(String, nullable=False)
    body_type = Column(String, nullable=False)  # html or text
    status = Column(String, nullable=False)  # SENT, FAILED, RETRYING
    attempts = Column(Integer, default=0)
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())


class SystemSetting(Base):
    __tablename__ = "system_settings"

    key = Column(String, primary_key=True, index=True)
    value = Column(String, nullable=False)  # Store as string, cast when reading
    type = Column(String, nullable=False)  # 'int', 'float', 'bool', 'string', 'json'
    description = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())


class SystemSettingLog(Base):
    __tablename__ = "system_setting_logs"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    admin_id = Column(String, nullable=True, index=True)  # Nullable if changed by system/migration
    key = Column(String, nullable=False, index=True)
    old_value = Column(String, nullable=True)
    new_value = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class LawyerLead(Base):
    __tablename__ = "lawyer_leads"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    case_id = Column(String, ForeignKey("cases.id"), nullable=False, index=True)
    lawyer_id = Column(String, ForeignKey("lawyers.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    status = Column(String, default="new", index=True)  # new, viewed, unlocked
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    case = relationship("Case")
    lawyer = relationship("Lawyer")
    user = relationship("User")


class LawyerClassicCase(Base):
    """律师经典案例"""
    __tablename__ = "lawyer_classic_cases"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    lawyer_id = Column(String, ForeignKey("lawyers.id"), nullable=False, index=True)
    title = Column(String, nullable=False)  # 标题
    summary = Column(String, nullable=False)  # 简介
    case_type = Column(String, nullable=False)  # 类型 (从 specialties 中选)
    client_demand = Column(String, nullable=False)  # 客户诉求
    final_result = Column(String, nullable=False)  # 最终结果
    
    # 语义搜索 embedding (1024维，使用 text-embedding-v4)
    embedding = Column(
        Vector(1024) if PGVECTOR_AVAILABLE else Text,
        nullable=True
    )
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    lawyer = relationship("Lawyer", back_populates="classic_cases")
    
    def get_searchable_text(self) -> str:
        """
        组合相关字段生成用于 embedding 的文本。
        """
        parts = []
        if self.title:
            parts.append(f"案件标题: {self.title}")
        if self.case_type:
            parts.append(f"案件类型: {self.case_type}")
        if self.summary:
            parts.append(f"案件简介: {self.summary}")
        if self.client_demand:
            parts.append(f"客户诉求: {self.client_demand}")
        if self.final_result:
            parts.append(f"处理结果: {self.final_result}")
        return "\n".join(parts)


class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)
    lawyer_id = Column(String, ForeignKey("lawyers.id"), nullable=True, index=True)
    content = Column(Text, nullable=False)
    rating = Column(Integer, nullable=True)  # 1-5
    status = Column(String, default="new")  # new, read, archived
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", backref="feedbacks")
    lawyer = relationship("Lawyer", backref="feedbacks")


# Import other models here to ensure they are registered with Base
# This prevents "failed to locate a name" errors during mapper initialization
from app.case_comment_models import CaseComment
from app.point_models import (
    UserPointAccount, LawyerPointAccount, PointTransaction,
    InvitationCode, InvitationUsage, DailyCheckin,
    CasePointUsage, LawyerCaseAccess
)
from app.legal_case_models import LegalCase

