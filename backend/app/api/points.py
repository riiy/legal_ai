"""
积分系统 API 端点

用户和律师的积分相关操作
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.database import get_db
from app.models import User, Lawyer
from app.auth_utils import get_current_user, get_current_lawyer
from app.services.point_service import point_service
from app.point_schemas import (
    PointAccountResponse, LawyerPointAccountResponse,
    TransactionResponse, TransactionListResponse,
    InvitationCodeCreate, InvitationCodeResponse, InvitationCodeListResponse,
    RedeemInvitationRequest,
    CheckinResponse,
    RechargeRequest, RechargeResponse
)
import uuid

router = APIRouter(prefix="/points", tags=["points"])


async def get_idempotency_key(x_operation_id: Optional[str] = Header(None, alias="X-Operation-ID")) -> Optional[str]:
    """获取幂等性Key (X-Operation-ID Header)"""
    return x_operation_id


# ==================== 用户积分端点 ====================

@router.get("/user/balance", response_model=PointAccountResponse)
async def get_user_balance(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户积分余额"""
    account = await point_service.get_user_account(current_user.id, db)
    if not account:
        raise HTTPException(status_code=404, detail="积分账户不存在")
    return account


@router.get("/user/transactions", response_model=TransactionListResponse)
async def get_user_transactions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """获取用户交易记录"""
    transactions, total = await point_service.get_transactions(
        "user", current_user.id, db, limit, offset
    )
    return {"transactions": transactions, "total": total}


@router.post("/user/checkin", response_model=CheckinResponse)
async def user_checkin(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """用户每日打卡"""
    try:
        result = await point_service.daily_checkin("user", current_user.id, db)
        await db.commit()
        return result
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=400, 
            detail=f"打卡失败: {str(e)}"
        )


@router.post("/user/invite", response_model=InvitationCodeResponse)
async def create_user_invitation(
    data: InvitationCodeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """生成用户邀请码"""
    if data.invitee_type not in ["user", "lawyer"]:
        raise HTTPException(status_code=400, detail="邀请类型必须是 user 或 lawyer")
    
    invitation = await point_service.generate_invitation_code(
        "user", current_user.id, data.invitee_type, db
    )
    # Eagerly access attributes BEFORE commit (commit expires objects)
    response = {
        "code": invitation.code,
        "invitee_type": invitation.invitee_type,
        "status": invitation.status,
        "points_awarded": invitation.points_awarded,
        "created_at": invitation.created_at
    }
    await db.commit()
    return response


@router.get("/user/invitations", response_model=InvitationCodeListResponse)
async def get_user_invitations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户的所有邀请码"""
    codes = await point_service.get_user_invitation_codes("user", current_user.id, db)
    # Convert ORM objects to dicts before session closes
    return {"codes": [
        {
            "code": c.code,
            "invitee_type": c.invitee_type,
            "status": c.status,
            "points_awarded": c.points_awarded,
            "created_at": c.created_at
        } for c in codes
    ]}


# ==================== 律师积分端点 ====================

@router.get("/lawyer/balance", response_model=LawyerPointAccountResponse)
async def get_lawyer_balance(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """获取律师积分余额"""
    account = await point_service.get_lawyer_account(current_lawyer.id, db)
    if not account:
        raise HTTPException(status_code=404, detail="积分账户不存在")
    return account


@router.get("/lawyer/transactions", response_model=TransactionListResponse)
async def get_lawyer_transactions(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """获取律师交易记录"""
    transactions, total = await point_service.get_transactions(
        "lawyer", current_lawyer.id, db, limit, offset
    )
    return {"transactions": transactions, "total": total}


@router.post("/lawyer/checkin", response_model=CheckinResponse)
async def lawyer_checkin(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """律师每日打卡"""
    try:
        result = await point_service.daily_checkin("lawyer", current_lawyer.id, db)
        await db.commit()
        return result
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=400, 
            detail=f"打卡失败: {str(e)}"
        )


@router.post("/lawyer/invite", response_model=InvitationCodeResponse)
async def create_lawyer_invitation(
    data: InvitationCodeCreate,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """生成律师邀请码"""
    if data.invitee_type not in ["user", "lawyer"]:
        raise HTTPException(status_code=400, detail="邀请类型必须是 user 或 lawyer")
    
    invitation = await point_service.generate_invitation_code(
        "lawyer", current_lawyer.id, data.invitee_type, db
    )
    # Eagerly access attributes BEFORE commit (commit expires objects)
    response = {
        "code": invitation.code,
        "invitee_type": invitation.invitee_type,
        "status": invitation.status,
        "points_awarded": invitation.points_awarded,
        "created_at": invitation.created_at
    }
    await db.commit()
    return response


@router.get("/lawyer/invitations", response_model=InvitationCodeListResponse)
async def get_lawyer_invitations(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """获取律师的所有邀请码"""
    codes = await point_service.get_user_invitation_codes("lawyer", current_lawyer.id, db)
    # Convert ORM objects to dicts before session closes
    return {"codes": [
        {
            "code": c.code,
            "invitee_type": c.invitee_type,
            "status": c.status,
            "points_awarded": c.points_awarded,
            "created_at": c.created_at
        } for c in codes
    ]}


@router.post("/lawyer/recharge", response_model=RechargeResponse)
async def lawyer_recharge(
    data: RechargeRequest,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
    operation_id: Optional[str] = Depends(get_idempotency_key)
):
    """律师充值（模拟，实际需要支付回调）"""
    # 注意：实际生产环境中，这个接口应该由支付回调触发
    # 这里为了演示，直接处理充值
    # 如果提供了 operation_id (幂等Key)，则作为 order_id 使用
    order_id = operation_id or str(uuid.uuid4())
    
    try:
        result = await point_service.recharge_lawyer(
            current_lawyer.id, data.amount, order_id, db
        )
        await db.commit()
        return result
    except ValueError as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500, 
            detail=f"充值处理失败: {str(e)}"
        )


# ==================== 公共端点（邀请码验证）====================

@router.get("/invitation/{code}")
async def check_invitation_code(
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """检查邀请码是否有效"""
    invitation = await point_service.get_invitation_code(code, db)
    if not invitation:
        raise HTTPException(status_code=404, detail="邀请码不存在")
    
    # Removed status check (codes are reusable)
    # Status check logic removed

    
    return {
        "valid": True,
        "invitee_type": invitation.invitee_type,
        "points_reward": invitation.points_awarded
    }
