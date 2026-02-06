
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models import Lawyer, LawyerClassicCase
from app.schemas import (
    LawyerClassicCaseCreate,
    LawyerClassicCaseUpdate,
    LawyerClassicCaseResponse
)
from app.auth_utils import get_current_lawyer
from app.services.recommendation_service import RecommendationService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/lawyer", tags=["lawyer-classic-cases"])


@router.get("/classic-cases", response_model=List[LawyerClassicCaseResponse])
async def get_my_classic_cases(
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """获取当前律师的经典案例列表"""
    result = await db.execute(
        select(LawyerClassicCase)
        .where(LawyerClassicCase.lawyer_id == current_lawyer.id)
        .order_by(LawyerClassicCase.created_at.desc())
    )
    return result.scalars().all()


@router.post("/classic-cases", response_model=LawyerClassicCaseResponse, status_code=status.HTTP_201_CREATED)
async def create_classic_case(
    case_data: LawyerClassicCaseCreate,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """创建新的经典案例"""
    # 验证 case_type 是否在律师的 specialties 中
    if current_lawyer.specialties and case_data.case_type not in current_lawyer.specialties:
        raise HTTPException(
            status_code=400,
            detail=f"案例类型必须是您的擅长领域之一: {', '.join(current_lawyer.specialties)}"
        )
    
    new_case = LawyerClassicCase(
        lawyer_id=current_lawyer.id,
        title=case_data.title,
        summary=case_data.summary,
        case_type=case_data.case_type,
        client_demand=case_data.client_demand,
        final_result=case_data.final_result
    )
    db.add(new_case)
    await db.flush()
    
    # 生成 embedding 用于语义匹配
    try:
        embedding = await RecommendationService.generate_classic_case_embedding(db, new_case)
        if embedding:
            new_case.embedding = embedding
            logger.info(f"Generated embedding for classic case {new_case.id}")
    except Exception as e:
        logger.warning(f"Failed to generate embedding for classic case {new_case.id}: {e}")
    
    await db.commit()
    await db.refresh(new_case)
    return new_case


@router.put("/classic-cases/{case_id}", response_model=LawyerClassicCaseResponse)
async def update_classic_case(
    case_id: str,
    case_data: LawyerClassicCaseUpdate,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """更新经典案例"""
    result = await db.execute(
        select(LawyerClassicCase)
        .where(LawyerClassicCase.id == case_id)
        .where(LawyerClassicCase.lawyer_id == current_lawyer.id)
    )
    classic_case = result.scalars().first()
    
    if not classic_case:
        raise HTTPException(status_code=404, detail="案例不存在")
    
    # 如果更新 case_type，验证是否在 specialties 中
    update_dict = case_data.model_dump(exclude_unset=True)
    if "case_type" in update_dict and current_lawyer.specialties:
        if update_dict["case_type"] not in current_lawyer.specialties:
            raise HTTPException(
                status_code=400,
                detail=f"案例类型必须是您的擅长领域之一: {', '.join(current_lawyer.specialties)}"
            )
    
    for key, value in update_dict.items():
        setattr(classic_case, key, value)
    
    # 重新生成 embedding（内容可能已更新）
    try:
        embedding = await RecommendationService.generate_classic_case_embedding(db, classic_case)
        if embedding:
            classic_case.embedding = embedding
            logger.info(f"Regenerated embedding for classic case {classic_case.id}")
    except Exception as e:
        logger.warning(f"Failed to regenerate embedding for classic case {classic_case.id}: {e}")
    
    await db.commit()
    await db.refresh(classic_case)
    return classic_case


@router.delete("/classic-cases/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_classic_case(
    case_id: str,
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    """删除经典案例"""
    result = await db.execute(
        select(LawyerClassicCase)
        .where(LawyerClassicCase.id == case_id)
        .where(LawyerClassicCase.lawyer_id == current_lawyer.id)
    )
    classic_case = result.scalars().first()
    
    if not classic_case:
        raise HTTPException(status_code=404, detail="案例不存在")
    
    await db.delete(classic_case)
    await db.commit()
    return None


# 公开接口 - 获取指定律师的经典案例
public_router = APIRouter(prefix="/lawyers", tags=["public-lawyers"])


@public_router.get("/{lawyer_id}/classic-cases", response_model=List[LawyerClassicCaseResponse])
async def get_lawyer_classic_cases(
    lawyer_id: str,
    db: AsyncSession = Depends(get_db)
):
    """获取指定律师的经典案例（公开）"""
    # 验证律师存在
    lawyer_result = await db.execute(
        select(Lawyer).where(Lawyer.id == lawyer_id)
    )
    if not lawyer_result.scalars().first():
        raise HTTPException(status_code=404, detail="律师不存在")
    
    result = await db.execute(
        select(LawyerClassicCase)
        .where(LawyerClassicCase.lawyer_id == lawyer_id)
        .order_by(LawyerClassicCase.created_at.desc())
    )
    return result.scalars().all()
