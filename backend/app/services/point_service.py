"""
积分服务类

处理所有积分相关的业务逻辑
"""

from datetime import date, datetime
from typing import Optional, Literal, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func as sql_func
from app.point_models import (
    UserPointAccount, LawyerPointAccount, PointTransaction,
    InvitationCode, InvitationUsage, DailyCheckin, CasePointUsage, LawyerCaseAccess
)
from app.models import Case, User
from app.services.settings_service import SettingsService
import uuid


class PointService:
    """积分服务"""

    # Helper to get settings with fallback to legacy constants if needed
    async def _get_setting(self, key: str, db: AsyncSession) -> Any:
        return await SettingsService.get_setting(key, db=db)

    async def get_user_register_points(self, db: AsyncSession) -> int:
        return await self._get_setting("user_registration_points", db)

    async def get_lawyer_register_points(self, db: AsyncSession) -> int:
        return await self._get_setting("lawyer_registration_points", db)

    # ==================== 账户管理 ====================

    async def create_user_account(
        self,
        user_id: str,
        db: AsyncSession,
        initial_points: int = 0
    ) -> UserPointAccount:
        """创建用户积分账户"""
        account = UserPointAccount(
            user_id=user_id,
            balance=initial_points,
            total_earned=initial_points
        )
        db.add(account)
        await db.flush()
        return account

    async def create_lawyer_account(
        self,
        lawyer_id: str,
        db: AsyncSession,
        initial_points: int = 0
    ) -> LawyerPointAccount:
        """创建律师积分账户"""
        account = LawyerPointAccount(
            lawyer_id=lawyer_id,
            balance=initial_points,
            total_earned=initial_points
        )
        db.add(account)
        await db.flush()
        return account

    async def get_user_account(
        self,
        user_id: str,
        db: AsyncSession,
        for_update: bool = False
    ) -> Optional[UserPointAccount]:
        """获取用户积分账户"""
        query = select(UserPointAccount).where(UserPointAccount.user_id == user_id)
        if for_update:
            query = query.with_for_update()
        result = await db.execute(query)
        return result.scalars().first()

    async def get_lawyer_account(
        self,
        lawyer_id: str,
        db: AsyncSession,
        for_update: bool = False
    ) -> Optional[LawyerPointAccount]:
        """获取律师积分账户"""
        query = select(LawyerPointAccount).where(LawyerPointAccount.lawyer_id == lawyer_id)
        if for_update:
            query = query.with_for_update()
        result = await db.execute(query)
        return result.scalars().first()

    async def get_user_balance(self, user_id: str, db: AsyncSession) -> int:
        """获取用户积分余额"""
        account = await self.get_user_account(user_id, db)
        return account.balance if account else 0

    async def get_lawyer_balance(self, lawyer_id: str, db: AsyncSession) -> int:
        """获取律师积分余额"""
        account = await self.get_lawyer_account(lawyer_id, db)
        return account.balance if account else 0

    # ==================== 积分操作 ====================

    async def add_points(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession
    ) -> PointTransaction:
        """增加积分"""
        if amount <= 0:
            raise ValueError("积分增加数量必须大于0")

        if account_type == "user":
            account = await self.get_user_account(account_id, db)
            if not account:
                raise ValueError("用户积分账户不存在")
            account.balance += amount
            account.total_earned += amount
        else:
            account = await self.get_lawyer_account(account_id, db)
            if not account:
                raise ValueError("律师积分账户不存在")
            account.balance += amount
            account.total_earned += amount

        # 创建交易记录
        transaction = PointTransaction(
            account_type=account_type,
            account_id=account_id,
            amount=amount,
            balance_after=account.balance,
            transaction_type=transaction_type,
            reference_id=reference_id,
            description=description
        )
        db.add(transaction)
        await db.flush()
        return transaction

    async def consume_points(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        amount: int,
        transaction_type: str,
        reference_id: Optional[str],
        description: str,
        db: AsyncSession
    ) -> PointTransaction:
        """消耗积分（使用行锁防止竞态条件）"""
        if amount < 0:
            raise ValueError("积分消耗数量不能小于0")

        if account_type == "user":
            account = await self.get_user_account(account_id, db, for_update=True)
            if not account:
                raise ValueError("用户积分账户不存在")
            if account.balance < amount:
                raise ValueError("积分余额不足")
            account.balance -= amount
            account.total_spent += amount
        else:
            account = await self.get_lawyer_account(account_id, db, for_update=True)
            if not account:
                raise ValueError("律师积分账户不存在")
            if account.balance < amount:
                raise ValueError("积分余额不足")
            account.balance -= amount
            account.total_spent += amount

        # 创建交易记录（负数表示支出）
        transaction = PointTransaction(
            account_type=account_type,
            account_id=account_id,
            amount=-amount,
            balance_after=account.balance,
            transaction_type=transaction_type,
            reference_id=reference_id,
            description=description
        )
        db.add(transaction)
        await db.flush()
        return transaction

    # ==================== 邀请系统 ====================

    async def generate_invitation_code(
        self,
        inviter_type: Literal["user", "lawyer"],
        inviter_id: str,
        invitee_type: Literal["user", "lawyer"], # Kept for API compatibility, but logic ignores strict type binding
        db: AsyncSession
    ) -> InvitationCode:
        """生成邀请码（每个用户/律师只有一个）"""
        # Check if code already exists
        result = await db.execute(
            select(InvitationCode).where(
                InvitationCode.inviter_type == inviter_type,
                InvitationCode.inviter_id == inviter_id
            )
        )
        existing = result.scalars().first()
        if existing:
            return existing

        invitation = InvitationCode(
            inviter_type=inviter_type,
            inviter_id=inviter_id,
            invitee_type="any", # Generic code
            points_awarded=0 # Determine at usage time based on config
        )
        db.add(invitation)
        await db.flush()
        return invitation

    async def get_invitation_code(
        self,
        code: str,
        db: AsyncSession
    ) -> Optional[InvitationCode]:
        """获取邀请码信息"""
        result = await db.execute(
            select(InvitationCode).where(InvitationCode.code == code)
        )
        return result.scalars().first()

    async def use_invitation_code(
        self,
        code: str,
        invitee_id: str,
        invitee_type: Literal["user", "lawyer"],
        db: AsyncSession
    ) -> bool:
        """使用邀请码"""
        invitation = await self.get_invitation_code(code, db)
        
        if not invitation:
            return False
        # No status check needed as codes are reusable
        
        # Determine points based on invitee type
        if invitee_type == "lawyer":
            points = await self._get_setting("lawyer_invite_points", db)
        else:
            points = await self._get_setting("user_invite_points", db)

        # Record usage
        usage = InvitationUsage(
            invitation_code=code,
            invitee_type=invitee_type,
            invitee_id=invitee_id,
            points_awarded=points
        )
        db.add(usage)

        # 给邀请人增加积分
        await self.add_points(
            invitation.inviter_type,
            invitation.inviter_id,
            points,
            "invite",
            code,
            f"邀请{'律师' if invitee_type == 'lawyer' else '用户'}成功",
            db
        )

        return True

    async def get_user_invitation_codes(
        self,
        inviter_type: Literal["user", "lawyer"],
        inviter_id: str,
        db: AsyncSession
    ) -> list[InvitationCode]:
        """获取用户的所有邀请码"""
        result = await db.execute(
            select(InvitationCode)
            .where(
                InvitationCode.inviter_type == inviter_type,
                InvitationCode.inviter_id == inviter_id
            )
            .order_by(InvitationCode.created_at.desc())
        )
        return list(result.scalars().all())

    # ==================== 每日打卡 ====================

    async def check_today_checkin(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession
    ) -> bool:
        """检查今天是否已打卡"""
        today = date.today()
        result = await db.execute(
            select(DailyCheckin).where(
                DailyCheckin.account_type == account_type,
                DailyCheckin.account_id == account_id,
                DailyCheckin.checkin_date == today
            )
        )
        return result.scalars().first() is not None

    async def daily_checkin(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession
    ) -> dict:
        """每日打卡"""
        today = date.today()

        # 检查是否已打卡
        if await self.check_today_checkin(account_type, account_id, db):
            return {
                "success": False,
                "points_awarded": 0,
                "message": "今天已经打卡过了",
                "today_checked": True
            }

        points_awarded = await self._get_setting("daily_checkin_points", db)

        # 创建打卡记录
        checkin = DailyCheckin(
            account_type=account_type,
            account_id=account_id,
            checkin_date=today,
            points_awarded=points_awarded
        )
        db.add(checkin)

        # 增加积分
        await self.add_points(
            account_type,
            account_id,
            points_awarded,
            "checkin",
            str(today),
            "每日打卡",
            db
        )

        return {
            "success": True,
            "points_awarded": points_awarded,
            "message": f"打卡成功！获得{points_awarded}积分",
            "today_checked": True
        }

    # ==================== 案件积分 ====================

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
        db: AsyncSession
    ) -> Optional[CasePointUsage]:
        """消耗案件创建的token并扣除积分"""
        tokens_per_point = await self._get_setting("token_cost_ratio", db)
        points_cost = self.calculate_points_from_tokens(tokens_used, tokens_per_point)
        
        if points_cost <= 0:
            return None

        # 扣除积分
        await self.consume_points(
            "user",
            user_id,
            points_cost,
            "case_chat",
            case_id,
            f"案件对话消耗{tokens_used}tokens",
            db
        )

        # 记录消耗
        usage = CasePointUsage(
            case_id=case_id,
            user_id=user_id,
            tokens_used=tokens_used,
            points_consumed=points_cost
        )
        db.add(usage)

        # 更新案件的积分统计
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
        # 检查是否已解锁
        access = await self.get_case_access(lawyer_id, case_id, db)
        if access and access.detail_unlocked:
            return {
                "success": True,
                "points_spent": 0,
                "new_balance": await self.get_lawyer_balance(lawyer_id, db),
                "message": "已解锁"
            }

        # 计算需要的积分（案件积分的50%）
        case_points = await self.get_case_points_cost(case_id, db)
        unlock_ratio = await self._get_setting("case_unlock_ratio", db)
        points_needed = max(1, int(case_points * unlock_ratio))  # 至少1积分

        # 检查余额
        balance = await self.get_lawyer_balance(lawyer_id, db)
        if balance < points_needed:
            return {
                "success": False,
                "points_spent": 0,
                "new_balance": balance,
                "message": f"积分不足，需要{points_needed}积分，当前余额{balance}"
            }

        # 扣除积分
        await self.consume_points(
            "lawyer",
            lawyer_id,
            points_needed,
            "case_view",
            case_id,
            "解锁案件详情",
            db
        )

        # 更新或创建访问记录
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
        # 必须先解锁详情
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

        # 计算需要的积分（案件积分的50%）
        case_points = await self.get_case_points_cost(case_id, db)
        contact_ratio = await self._get_setting("contact_unlock_ratio", db)
        points_needed = max(1, int(case_points * contact_ratio))

        # 检查余额
        balance = await self.get_lawyer_balance(lawyer_id, db)
        if balance < points_needed:
            return {
                "success": False,
                "points_spent": 0,
                "new_balance": balance,
                "message": f"积分不足，需要{points_needed}积分，当前余额{balance}"
            }

        # 扣除积分
        await self.consume_points(
            "lawyer",
            lawyer_id,
            points_needed,
            "case_contact",
            case_id,
            "解锁用户联系方式",
            db
        )

        # 更新访问记录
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

        # 获取账户
        account = await self.get_lawyer_account(lawyer_id, db)
        if not account:
            raise ValueError("律师积分账户不存在")

        # 增加积分
        await self.add_points(
            "lawyer",
            lawyer_id,
            points_to_add,
            "recharge",
            order_id,
            f"充值{amount_yuan}元",
            db
        )

        # 更新充值统计
        account.total_recharged += amount_yuan

        return {
            "success": True,
            "points_added": points_to_add,
            "new_balance": account.balance,
            "order_id": order_id,
            "message": f"充值成功，获得{points_to_add}积分"
        }

    # ==================== 交易记录查询 ====================

    async def get_transactions(
        self,
        account_type: Literal["user", "lawyer"],
        account_id: str,
        db: AsyncSession,
        limit: int = 50,
        offset: int = 0
    ) -> tuple[list[PointTransaction], int]:
        """获取交易记录"""
        # 查询总数
        count_result = await db.execute(
            select(sql_func.count(PointTransaction.id)).where(
                PointTransaction.account_type == account_type,
                PointTransaction.account_id == account_id
            )
        )
        total = count_result.scalar() or 0

        # 查询记录
        result = await db.execute(
            select(PointTransaction)
            .where(
                PointTransaction.account_type == account_type,
                PointTransaction.account_id == account_id
            )
            .order_by(PointTransaction.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        transactions = list(result.scalars().all())

        return transactions, total


# 单例服务实例
point_service = PointService()
