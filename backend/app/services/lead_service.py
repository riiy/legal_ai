
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import LawyerLead, Case, Lawyer, User
from app.point_models import LawyerCaseAccess, PointTransaction
from app.services.point_service import point_service

from sqlalchemy.orm import joinedload

class LeadService:
    async def create_lead(
        self, 
        db: AsyncSession, 
        case_id: str, 
        lawyer_id: str, 
        user_id: str
    ) -> LawyerLead:
        """为律师创建新的案源（Lead）"""
        # 检查是否已存在
        result = await db.execute(
            select(LawyerLead)
            .options(joinedload(LawyerLead.case))
            .where(
                LawyerLead.case_id == case_id,
                LawyerLead.lawyer_id == lawyer_id
            )
        )
        existing = result.scalars().first()
        if existing:
            return existing

        lead = LawyerLead(
            case_id=case_id,
            lawyer_id=lawyer_id,
            user_id=user_id,
            status="new"
        )
        db.add(lead)
        await db.flush()
        # Fetch with case
        result = await db.execute(
            select(LawyerLead)
            .options(joinedload(LawyerLead.case))
            .where(LawyerLead.id == lead.id)
        )
        return result.scalars().first()

    async def get_lawyer_leads(
        self, 
        db: AsyncSession, 
        lawyer_id: str
    ) -> List[LawyerLead]:
        """获取律师的所有案源"""
        result = await db.execute(
            select(LawyerLead)
            .join(Case, LawyerLead.case_id == Case.id)
            .options(joinedload(LawyerLead.case))
            .where(
                LawyerLead.lawyer_id == lawyer_id,
                Case.is_deleted == False
            )
            .order_by(LawyerLead.created_at.desc())
        )
        return list(result.scalars().all())

    async def process_free_unlock(
        self, 
        db: AsyncSession, 
        lead_id: str, 
        lawyer_id: str
    ) -> Tuple[bool, str]:
        """免费解锁案源"""
        result = await db.execute(
            select(LawyerLead).where(
                LawyerLead.id == lead_id,
                LawyerLead.lawyer_id == lawyer_id
            )
        )
        lead = result.scalars().first()
        if not lead:
            return False, "案源不存在"

        # 检查是否已解锁
        access_result = await db.execute(
            select(LawyerCaseAccess).where(
                LawyerCaseAccess.lawyer_id == lawyer_id,
                LawyerCaseAccess.case_id == lead.case_id
            )
        )
        access = access_result.scalars().first()
        
        if access and access.detail_unlocked and access.contact_unlocked:
            lead.status = "unlocked"
            await db.flush()
            return True, "已解锁"

        # 执行免费解锁（0积分消耗）
        # 创建交易记录用于审计
        try:
            await point_service.consume_points(
                account_type="lawyer",
                account_id=lawyer_id,
                amount=0,
                transaction_type="case_view",
                reference_id=lead.case_id,
                description="免费解锁定向案源详情",
                db=db
            )

            await point_service.consume_points(
                account_type="lawyer",
                account_id=lawyer_id,
                amount=0,
                transaction_type="case_contact",
                reference_id=lead.case_id,
                description="免费解锁定向案源联系方式",
                db=db
            )
        except Exception as e:
            # Log the error but continue with unlock since it's free
            import logging
            logging.error(f"Failed to create audit records for free unlock by lawyer {lawyer_id} for case {lead.case_id}: {str(e)}")
            # Continue with unlock process

        # 更新或创建访问记录
        if not access:
            access = LawyerCaseAccess(
                lawyer_id=lawyer_id,
                case_id=lead.case_id,
                detail_unlocked=True,
                contact_unlocked=True,
                detail_points_paid=0,
                contact_points_paid=0
            )
            db.add(access)
        else:
            access.detail_unlocked = True
            access.contact_unlocked = True

        lead.status = "unlocked"
        await db.flush()
        
        return True, "解锁成功"

# 单例服务
lead_service = LeadService()
