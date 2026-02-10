"""
案件评论数据模型

律师可以对案件发表专业评论，用户可以回复
"""

from sqlalchemy import Column, String, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base, generate_uuid
import uuid # keep for compatibility if needed, but generate_uuid uses it internally in database.py


class CaseComment(Base):
    """案件评论"""
    __tablename__ = "case_comments"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    case_id = Column(String, ForeignKey("cases.id"), nullable=False, index=True)
    
    # 评论者信息（律师或用户，二选一）
    lawyer_id = Column(String, ForeignKey("lawyers.id"), nullable=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)
    
    # 评论内容
    content = Column(Text, nullable=False)
    
    # 评论类型：True=律师评论, False=用户回复
    is_lawyer_comment = Column(Boolean, nullable=False)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联
    case = relationship("Case", back_populates="comments")
    lawyer = relationship("Lawyer", backref="case_comments")
    user = relationship("User", backref="case_comments")
