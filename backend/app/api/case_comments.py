"""
案件评论 API 端点

律师发表评论、用户回复
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List

from app.database import get_db
from app.models import Case, Lawyer, User
from app.case_comment_models import CaseComment
from app.case_comment_schemas import (
    CaseCommentCreate,
    CaseCommentResponse,
    CaseCommentsListResponse,
    CommentPointsAwardedResponse,
)
from app.auth_utils import get_current_lawyer, get_current_user
from app.services.point_service import point_service
from app.services.settings_service import SettingsService

router = APIRouter(tags=["case-comments"])


# ============== 律师端 API ==============

@router.post("/lawyer/cases/{case_id}/comments", response_model=CommentPointsAwardedResponse)
async def lawyer_create_comment(
    case_id: str,
    comment_data: CaseCommentCreate,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """律师对案件发表评论"""
    # 检查案件是否存在
    result = await db.execute(
        select(Case).where(Case.id == case_id, Case.is_deleted == False)
    )
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")

    # 检查是否已有评论（用于判断是否首次评论）
    existing_result = await db.execute(
        select(CaseComment).where(
            and_(
                CaseComment.case_id == case_id,
                CaseComment.lawyer_id == current_lawyer.id,
                CaseComment.is_lawyer_comment == True
            )
        ).limit(1)
    )
    existing_comment = existing_result.scalars().first()
    is_first_comment = existing_comment is None

    # 创建评论
    new_comment = CaseComment(
        case_id=case_id,
        lawyer_id=current_lawyer.id,
        user_id=None,
        content=comment_data.content,
        is_lawyer_comment=True
    )
    db.add(new_comment)

    # 首次评论奖励积分
    points_awarded = 0
    if is_first_comment:
        try:
            # 奖励律师积分（从系统设置获取）
            points_awarded = await SettingsService.get_setting("case_comment_points", default=10, db=db)
            await point_service.add_points(
                account_type="lawyer",
                account_id=current_lawyer.id,
                amount=points_awarded,
                transaction_type="case_comment",
                reference_id=case_id,
                description=f"案件评论奖励",
                db=db
            )
        except Exception as e:
            # 积分奖励失败不影响评论发表
            print(f"积分奖励失败: {e}")
            points_awarded = 0

    await db.commit()
    await db.refresh(new_comment)

    return {
        "comment": {
            "id": new_comment.id,
            "case_id": new_comment.case_id,
            "lawyer_id": new_comment.lawyer_id,
            "user_id": new_comment.user_id,
            "lawyer_name": current_lawyer.name,
            "content": new_comment.content,
            "is_lawyer_comment": new_comment.is_lawyer_comment,
            "created_at": new_comment.created_at,
        },
        "points_awarded": points_awarded,
        "is_first_comment": is_first_comment,
        "message": "评论已发表" + (f"，获得{points_awarded}积分奖励" if points_awarded > 0 else "")
    }


@router.get("/lawyer/cases/{case_id}/comments", response_model=CaseCommentsListResponse)
async def lawyer_get_comments(
    case_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """获取案件评论（律师视角，只返回自己与用户的互动）"""
    # 检查案件是否存在
    result = await db.execute(
        select(Case).where(Case.id == case_id, Case.is_deleted == False)
    )
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")

    # 查询该律师的评论和用户对该律师的回复
    # 律师评论：lawyer_id = current_lawyer.id
    # 用户回复：需要通过关联逻辑判断（同一个对话线程）
    # 简化实现：律师只能看到自己发的评论 + 用户发的所有回复
    comments_result = await db.execute(
        select(CaseComment).where(
            and_(
                CaseComment.case_id == case_id,
                # 只获取该律师的评论或用户的回复
                (
                    (CaseComment.lawyer_id == current_lawyer.id) |
                    (CaseComment.is_lawyer_comment == False)
                )
            )
        ).order_by(CaseComment.created_at.asc())
    )
    comments = comments_result.scalars().all()

    # 检查是否已评论过
    has_commented = any(c.lawyer_id == current_lawyer.id for c in comments)

    # 获取律师名称
    lawyer_ids = list(set(c.lawyer_id for c in comments if c.lawyer_id))
    lawyers_map = {}
    if lawyer_ids:
        lawyers_result = await db.execute(
            select(Lawyer).where(Lawyer.id.in_(lawyer_ids))
        )
        for lawyer in lawyers_result.scalars().all():
            lawyers_map[lawyer.id] = lawyer.name

    return {
        "comments": [
            {
                "id": c.id,
                "case_id": c.case_id,
                "lawyer_id": c.lawyer_id,
                "user_id": c.user_id,
                "lawyer_name": lawyers_map.get(c.lawyer_id) if c.lawyer_id else None,
                "content": c.content,
                "is_lawyer_comment": c.is_lawyer_comment,
                "created_at": c.created_at,
            }
            for c in comments
        ],
        "has_commented": has_commented
    }


# ============== 用户端 API ==============

@router.post("/cases/{case_id}/comments", response_model=CaseCommentResponse)
async def user_create_comment(
    case_id: str,
    comment_data: CaseCommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """用户回复律师评论"""
    # 检查案件是否存在且属于当前用户
    result = await db.execute(
        select(Case).where(
            Case.id == case_id,
            Case.user_id == current_user.id,
            Case.is_deleted == False
        )
    )
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在或无权访问")

    # 创建回复
    new_comment = CaseComment(
        case_id=case_id,
        lawyer_id=None,
        user_id=current_user.id,
        content=comment_data.content,
        is_lawyer_comment=False
    )
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)

    return {
        "id": new_comment.id,
        "case_id": new_comment.case_id,
        "lawyer_id": new_comment.lawyer_id,
        "user_id": new_comment.user_id,
        "lawyer_name": None,
        "content": new_comment.content,
        "is_lawyer_comment": new_comment.is_lawyer_comment,
        "created_at": new_comment.created_at,
    }


@router.get("/cases/{case_id}/comments", response_model=CaseCommentsListResponse)
async def user_get_comments(
    case_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取案件评论（用户视角，返回所有律师的评论）"""
    # 检查案件是否存在且属于当前用户
    result = await db.execute(
        select(Case).where(
            Case.id == case_id,
            Case.user_id == current_user.id,
            Case.is_deleted == False
        )
    )
    case = result.scalars().first()
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在或无权访问")

    # 查询所有评论
    comments_result = await db.execute(
        select(CaseComment).where(CaseComment.case_id == case_id)
        .order_by(CaseComment.created_at.asc())
    )
    comments = comments_result.scalars().all()

    # 获取所有律师名称
    lawyer_ids = list(set(c.lawyer_id for c in comments if c.lawyer_id))
    lawyers_map = {}
    if lawyer_ids:
        lawyers_result = await db.execute(
            select(Lawyer).where(Lawyer.id.in_(lawyer_ids))
        )
        for lawyer in lawyers_result.scalars().all():
            lawyers_map[lawyer.id] = lawyer.name

    return {
        "comments": [
            {
                "id": c.id,
                "case_id": c.case_id,
                "lawyer_id": c.lawyer_id,
                "user_id": c.user_id,
                "lawyer_name": lawyers_map.get(c.lawyer_id) if c.lawyer_id else None,
                "content": c.content,
                "is_lawyer_comment": c.is_lawyer_comment,
                "created_at": c.created_at,
            }
            for c in comments
        ],
        "has_commented": False  # 用户端不需要此字段，但保持接口一致
    }
