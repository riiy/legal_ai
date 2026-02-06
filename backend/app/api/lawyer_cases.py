"""
律师案件访问 API 端点

律师查看案件列表、解锁案件详情和联系方式
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.database import get_db
from app.models import Case, Lawyer, User
from app.auth_utils import get_current_lawyer
from app.services.point_service import point_service
from app.point_schemas import (
    CaseSummaryForLawyer, CaseDetailForLawyer,
    CaseAccessStatus, UnlockCaseResponse
)

router = APIRouter(prefix="/lawyer/cases", tags=["lawyer-cases"])


@router.get("", response_model=List[CaseSummaryForLawyer])
async def get_cases_for_lawyer(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db),
    status: Optional[str] = Query(None, description="筛选案件状态"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """获取案件列表（律师视角，只显示摘要）"""
    # 查询所有已分析完成且未删除的案件
    # 且这些案件没有通过 LawyerLead 分配给特定律师 (即定向案源不出现在最新列表中)
    from app.models import LawyerLead
    subquery_leads = select(LawyerLead.case_id)
    
    query = select(Case).where(
        Case.status == "analyzed", 
        Case.is_deleted == False,
        ~Case.id.in_(subquery_leads)
    )
    
    if status:
        query = query.where(Case.status == status)
    
    query = query.order_by(Case.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    cases = result.scalars().all()

    # 获取律师对这些案件的访问状态
    case_summaries = []
    for case in cases:
        access = await point_service.get_case_access(current_lawyer.id, case.id, db)
        
        # 生成摘要（从对话中提取前几句）
        # 生成标题
        title = None
        if case.analysis and isinstance(case.analysis, dict) :
            if "title" in case.analysis:
                title = case.analysis["title"]
        
        # 生成摘要（优先使用 AI 分析摘要，否则从对话中提取）
        summary = None
        if case.analysis and isinstance(case.analysis, dict) and "summary" in case.analysis:
            summary = case.analysis["summary"]
        
        if not summary and case.conversation and len(case.conversation) > 0:
            # 获取用户的第一条消息作为摘要
            for msg in case.conversation:
                if msg.get("role") == "user":
                    content = msg.get("content", "")
                    summary = content[:100] + "..." if len(content) > 100 else content
                    break
        
        case_summaries.append({
            "id": case.id,
            "status": case.status,
            "win_rate": case.win_rate,
            "total_points_cost": case.total_points_cost or 0,
            "created_at": case.created_at,
            "title": title,
            "summary": summary,
            "detail_unlocked": access.detail_unlocked if access else False,
            "contact_unlocked": access.contact_unlocked if access else False
        })
    
    return case_summaries


@router.get("/{case_id}/access-status", response_model=CaseAccessStatus)
async def get_case_access_status(
    case_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """获取案件访问状态和解锁费用"""
    # 检查案件是否存在且未删除
    result = await db.execute(select(Case).where(Case.id == case_id, Case.is_deleted == False))
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")

    # 获取访问状态
    access = await point_service.get_case_access(current_lawyer.id, case_id, db)
    case_points = case.total_points_cost or 0
    half_points = max(1, case_points // 2)

    return {
        "case_id": case_id,
        "detail_unlocked": access.detail_unlocked if access else False,
        "contact_unlocked": access.contact_unlocked if access else False,
        "detail_points_cost": half_points,
        "contact_points_cost": half_points
    }


@router.post("/{case_id}/unlock-detail", response_model=UnlockCaseResponse)
async def unlock_case_detail(
    case_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """解锁案件详情（扣除50%积分）"""
    # 检查案件是否存在且未删除
    result = await db.execute(select(Case).where(Case.id == case_id, Case.is_deleted == False))
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")

    try:
        # 解锁详情
        unlock_result = await point_service.unlock_case_detail(
            current_lawyer.id, case_id, db
        )
        
        if unlock_result["success"]:
            await db.commit()
        else:
            await db.rollback()
        
        return unlock_result
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=400, 
            detail=f"解锁失败: {str(e)}"
        )


@router.post("/{case_id}/unlock-contact", response_model=UnlockCaseResponse)
async def unlock_case_contact(
    case_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """解锁用户联系方式（扣除另外50%积分）"""
    # 检查案件是否存在且未删除
    result = await db.execute(select(Case).where(Case.id == case_id, Case.is_deleted == False))
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")

    try:
        # 解锁联系方式
        unlock_result = await point_service.unlock_case_contact(
            current_lawyer.id, case_id, db
        )
        
        if unlock_result["success"]:
            await db.commit()
        else:
            await db.rollback()
        
        return unlock_result
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=400, 
            detail=f"解锁失败: {str(e)}"
        )


@router.get("/{case_id}", response_model=CaseDetailForLawyer)
async def get_case_detail_for_lawyer(
    case_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """获取案件详情（需要先解锁）"""
    # 检查案件是否存在且未删除
    result = await db.execute(select(Case).where(Case.id == case_id, Case.is_deleted == False))
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")

    # 检查是否已解锁详情
    access = await point_service.get_case_access(current_lawyer.id, case_id, db)
    if not access or not access.detail_unlocked:
        raise HTTPException(status_code=403, detail="请先解锁案件详情")

    # 构建响应
    response = {
        "id": case.id,
        "status": case.status,
        "win_rate": case.win_rate,
        "conversation": case.conversation or [],
        "evidence": case.evidence or [],
        "analysis": case.analysis,
        "total_points_cost": case.total_points_cost or 0,
        "created_at": case.created_at,
        "updated_at": case.updated_at,
        "user_contact": None
    }

    # 如果已解锁联系方式，获取用户信息
    if access.contact_unlocked:
        user_result = await db.execute(select(User).where(User.id == case.user_id))
        user = user_result.scalars().first()
        if user:
            response["user_contact"] = {
                "name": user.name,
                "email": user.email
            }

    return response
