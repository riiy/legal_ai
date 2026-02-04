"""
案件评论数据模式（Schemas）

定义案件评论相关的请求和响应模型
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


class CaseCommentCreate(BaseModel):
    """创建评论请求"""
    content: str = Field(..., min_length=1, max_length=2000, description="评论内容")


class CaseCommentResponse(BaseModel):
    """评论响应"""
    id: str
    case_id: str = Field(alias="caseId")
    lawyer_id: Optional[str] = Field(None, alias="lawyerId")
    user_id: Optional[str] = Field(None, alias="userId")
    lawyer_name: Optional[str] = Field(None, alias="lawyerName")
    content: str
    is_lawyer_comment: bool = Field(alias="isLawyerComment")
    created_at: datetime = Field(alias="createdAt")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CaseCommentsListResponse(BaseModel):
    """评论列表响应"""
    comments: List[CaseCommentResponse]
    has_commented: bool = Field(alias="hasCommented", description="律师是否已评论过此案件")

    model_config = ConfigDict(populate_by_name=True)


class CommentPointsAwardedResponse(BaseModel):
    """发表评论响应（包含积分奖励信息）"""
    comment: CaseCommentResponse
    points_awarded: int = Field(alias="pointsAwarded", description="获得的积分奖励")
    is_first_comment: bool = Field(alias="isFirstComment", description="是否为首次评论")
    message: str

    model_config = ConfigDict(populate_by_name=True)
