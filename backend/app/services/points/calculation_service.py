"""
Case-related points operations.

Handles token-to-points calculation, case creation checks,
case token consumption, and lawyer case access/unlocking.
"""

import time
from typing import Optional, Literal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.point_models import CasePointUsage, LawyerCaseAccess
from app.models import Case


class CasePointsMixin:
    """Mixin providing case-related points functionality."""

    def calculate_points_from_tokens(self, tokens: int, tokens_per_point: int) -> int:
        """根据token数计算积分消耗"""
        return (tokens + tokens_per_point - 1) // tokens_per_point  # 向上取整

    async def can_user_create_case(self, user_id: str, db: AsyncSession) -> bool:
        """检查用户是否有足够积分创建案件"""
        balance = await self.get_user_balance(user_id, db)
        return balance > 0

    async def consume_case_tokens(
        self,
        user_id: str,
        case_id: str,
        tokens_used: int,
        db: AsyncSession,
        description_prefix: str = "案件对话"
    ) -> Optional[CasePointUsage]:
        """消耗案件创建的token并扣除积分"""
        tokens_per_point = await self._get_setting("token_cost_ratio", db)
        points_cost = self.calculate_points_from_tokens(tokens_used, tokens_per_point)

        if points_cost <= 0:
            return None

        await self.consume_points(
            "user",
            user_id,
            points_cost,
            "case_chat",
            case_id,
            f"{description_prefix}消耗{tokens_used}tokens",
            db,
            operation_id=f"case_chat_{case_id}_{user_id}_{tokens_used}_{description_prefix}_{int(time.time())}"
        )

        usage = CasePointUsage(
            case_id=case_id,
            user_id=user_id,
            tokens_used=tokens_used,
            points_consumed=points_cost
        )
        db.add(usage)

        result = await db.execute(select(Case).where(Case.id == case_id))
        case = result.scalars().first()
        if case:
            case.total_tokens_used = (case.total_tokens_used or 0) + tokens_used
            case.total_points_cost = (case.total_points_cost or 0) + points_cost

        await db.flush()
        return usage

    # ==================== 律师案件访问 ====================

    async def get_case_access(
        self,
        lawyer_id: str,
        case_id: str,
        db: AsyncSession
    ) -> Optional[LawyerCaseAccess]:
        """获取律师对案件的访问记录"""
        result = await db.execute(
            select(LawyerCaseAccess).where(
                LawyerCaseAccess.lawyer_id == lawyer_id,
                LawyerCaseAccess.case_id == case_id
            )
        )
        return result.scalars().first()

    async def get_case_points_cost(self, case_id: str, db: AsyncSession) -> int:
        """获取案件的积分价值"""
        result = await db.execute(select(Case).where(Case.id == case_id))
        case = result.scalars().first()
        if not case:
            return 0
        return case.total_points_cost or 0

    async def unlock_case_detail(
        self,
        lawyer_id: str,
        case_id: str,
        db: AsyncSession
    ) -> dict:
        """律师解锁案件详情（扣除50%积分）"""
        access = await self.get_case_access(lawyer_id, case_id, db)
        if access and access.detail_unlocked:
            return {
                "success": True,
                "points_spent": 0,
                "new_balance": await self.get_lawyer_balance(lawyer_id, db),
                "message": "已解锁"
            }

        case_points = await self.get_case_points_cost(case_id, db)
        unlock_ratio = await self._get_setting("case_unlock_ratio", db)
        points_needed = max(1, int(case_points * unlock_ratio))

        balance = await self.get_lawyer_balance(lawyer_id, db)
        if balance < points_needed:
            return {
                "success": False,
                "points_spent": 0,
                "new_balance": balance,
                "message": f"积分不足，需要{points_needed}积分，当前余额{balance}"
            }

        await self.consume_points(
            "lawyer",
            lawyer_id,
            points_needed,
            "case_view",
            case_id,
            "解锁案件详情",
            db,
            operation_id=f"case_view_{lawyer_id}_{case_id}"
        )

        if not access:
            access = LawyerCaseAccess(
                lawyer_id=lawyer_id,
                case_id=case_id,
                detail_unlocked=True,
                detail_points_paid=points_needed
            )
            db.add(access)
        else:
            access.detail_unlocked = True
            access.detail_points_paid = points_needed

        await db.flush()

        return {
            "success": True,
            "points_spent": points_needed,
            "new_balance": await self.get_lawyer_balance(lawyer_id, db),
            "message": f"解锁成功，消耗{points_needed}积分"
        }

    async def unlock_case_contact(
        self,
        lawyer_id: str,
        case_id: str,
        db: AsyncSession
    ) -> dict:
        """律师解锁用户联系方式（扣除另外50%积分）"""
        access = await self.get_case_access(lawyer_id, case_id, db)
        if not access or not access.detail_unlocked:
            return {
                "success": False,
                "points_spent": 0,
                "new_balance": await self.get_lawyer_balance(lawyer_id, db),
                "message": "请先解锁案件详情"
            }

        if access.contact_unlocked:
            return {
                "success": True,
                "points_spent": 0,
                "new_balance": await self.get_lawyer_balance(lawyer_id, db),
                "message": "已解锁联系方式"
            }

        case_points = await self.get_case_points_cost(case_id, db)
        contact_ratio = await self._get_setting("contact_unlock_ratio", db)
        points_needed = max(1, int(case_points * contact_ratio))

        balance = await self.get_lawyer_balance(lawyer_id, db)
        if balance < points_needed:
            return {
                "success": False,
                "points_spent": 0,
                "new_balance": balance,
                "message": f"积分不足，需要{points_needed}积分，当前余额{balance}"
            }

        await self.consume_points(
            "lawyer",
            lawyer_id,
            points_needed,
            "case_contact",
            case_id,
            "解锁用户联系方式",
            db,
            operation_id=f"case_contact_{lawyer_id}_{case_id}"
        )

        access.contact_unlocked = True
        access.contact_points_paid = points_needed

        await db.flush()

        return {
            "success": True,
            "points_spent": points_needed,
            "new_balance": await self.get_lawyer_balance(lawyer_id, db),
            "message": f"解锁成功，消耗{points_needed}积分"
        }

    # ==================== 律师充值 ====================

    async def recharge_lawyer(
        self,
        lawyer_id: str,
        amount_yuan: int,
        order_id: str,
        db: AsyncSession
    ) -> dict:
        """律师充值"""
        recharge_rate = await self._get_setting("lawyer_recharge_rate", db)
        points_to_add = amount_yuan * recharge_rate

        account = await self.get_lawyer_account(lawyer_id, db)
        if not account:
            raise ValueError("律师积分账户不存在")

        await self.add_points(
            "lawyer",
            lawyer_id,
            points_to_add,
            "recharge",
            order_id,
            f"充值{amount_yuan}元",
            db,
            operation_id=f"recharge_{lawyer_id}_{order_id}"
        )

        account.total_recharged += amount_yuan

        return {
            "success": True,
            "points_added": points_to_add,
            "new_balance": account.balance,
            "order_id": order_id,
            "message": f"充值成功，获得{points_to_add}积分"
        }
