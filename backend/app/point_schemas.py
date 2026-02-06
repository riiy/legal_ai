"""
积分系统数据模式（Schemas）

定义积分相关的请求和响应模型
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date


# 积分账户响应
class PointAccountResponse(BaseModel):
    """积分账户信息"""
    balance: int = Field(description="当前积分余额")
    total_earned: int = Field(description="累计获得积分")
    total_spent: int = Field(description="累计消耗积分")

    model_config = ConfigDict(from_attributes=True)


class LawyerPointAccountResponse(PointAccountResponse):
    """律师积分账户信息"""
    total_recharged: int = Field(description="累计充值金额（元）")


# 交易记录
class TransactionResponse(BaseModel):
    """积分交易记录"""
    id: str
    amount: int = Field(description="交易金额，正数收入，负数支出")
    balance_after: int = Field(description="交易后余额")
    transaction_type: str = Field(description="交易类型")
    reference_id: Optional[str] = Field(None, description="关联ID")
    description: str = Field(description="交易描述")
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TransactionListResponse(BaseModel):
    """交易记录列表"""
    transactions: List[TransactionResponse]
    total: int


# 邀请码
class InvitationCodeCreate(BaseModel):
    """创建邀请码请求"""
    invitee_type: str = Field(description="邀请目标类型: user 或 lawyer")


class InvitationCodeResponse(BaseModel):
    """邀请码信息"""
    code: str
    invitee_type: str
    status: str
    points_awarded: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InvitationCodeListResponse(BaseModel):
    """邀请码列表"""
    codes: List[InvitationCodeResponse]


class RedeemInvitationRequest(BaseModel):
    """使用邀请码请求（注册时）"""
    code: str = Field(description="邀请码")


# 打卡
class CheckinResponse(BaseModel):
    """打卡响应"""
    success: bool
    points_awarded: int = Field(description="获得的积分")
    message: str
    today_checked: bool = Field(description="今天是否已打卡")


# 充值
class RechargeRequest(BaseModel):
    """充值请求"""
    amount: int = Field(ge=10, description="充值金额（元），最低10元")


class RechargeResponse(BaseModel):
    """充值响应"""
    success: bool
    points_added: int = Field(description="增加的积分")
    new_balance: int = Field(description="充值后余额")
    order_id: str = Field(description="订单ID")
    message: str


# 案件访问
class CaseAccessStatus(BaseModel):
    """案件访问状态"""
    case_id: str
    detail_unlocked: bool = Field(description="是否已解锁详情")
    contact_unlocked: bool = Field(description="是否已解锁联系方式")
    detail_points_cost: int = Field(description="解锁详情需要的积分")
    contact_points_cost: int = Field(description="解锁联系方式需要的积分")


class UnlockCaseResponse(BaseModel):
    """解锁案件响应"""
    success: bool
    points_spent: int = Field(description="消耗的积分")
    new_balance: int = Field(description="解锁后余额")
    message: str


# 案件摘要（给律师看的列表）
class CaseSummaryForLawyer(BaseModel):
    """律师视角的案件摘要"""
    id: str
    status: str
    win_rate: Optional[int] = Field(None, description="胜诉率预测")
    total_points_cost: int = Field(description="案件积分价值")
    created_at: datetime
    # 摘要信息（不包含详情）
    title: Optional[str] = Field(None, description="案件标题")
    summary: Optional[str] = Field(None, description="案件简要描述")
    # 访问状态
    detail_unlocked: bool = False
    contact_unlocked: bool = False

    model_config = ConfigDict(from_attributes=True)


class CaseDetailForLawyer(BaseModel):
    """律师视角的案件详情（需解锁）"""
    id: str
    status: str
    win_rate: Optional[int] = Field(None, description="胜诉率预测")
    conversation: List[dict] = Field(description="对话记录")
    evidence: List[dict] = Field(description="证据列表")
    analysis: Optional[dict] = Field(None, description="分析结果")
    total_points_cost: int
    created_at: datetime
    updated_at: datetime
    # 用户联系方式（需二次解锁）
    user_contact: Optional[dict] = Field(None, description="用户联系方式")

    model_config = ConfigDict(from_attributes=True)
