"""
Shared utilities and base functionality for the points system.

Contains account management, settings access, retry logic, and
duplicate operation detection used across all points modules.
"""

import asyncio
import logging
import uuid
from typing import Optional, Literal, Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.point_models import (
    UserPointAccount, LawyerPointAccount, PointTransaction,
)
from app.services.settings_service import SettingsService


logger = logging.getLogger(__name__)


class PointsBase:
    """Base class with shared points system functionality."""

    def __init__(self):
        self._operation_semaphore = asyncio.Semaphore(1)

    async def _retry_on_conflict(self, operation, max_retries: int = 3):
        """重试机制处理并发冲突"""
        for attempt in range(max_retries):
            try:
                return await operation()
            except (IntegrityError, Exception) as e:
                if attempt == max_retries - 1:
                    raise
                await asyncio.sleep(0.1 * (2 ** attempt))

    async def _get_setting(self, key: str, db: AsyncSession) -> Any:
        """Get a system setting value."""
        return await SettingsService.get_setting(key, db=db)

    async def get_user_register_points(self, db: AsyncSession) -> int:
        """Get the number of points awarded for user registration."""
        return await self._get_setting("user_registration_points", db)

    async def get_lawyer_register_points(self, db: AsyncSession) -> int:
        """Get the number of points awarded for lawyer registration."""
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

    # ==================== Duplicate Detection ====================

    async def _check_duplicate_operation(
        self,
        operation_id: str,
        db: AsyncSession
    ) -> Optional[PointTransaction]:
        """检查是否存在重复的操作ID"""
        result = await db.execute(
            select(PointTransaction).where(
                PointTransaction.operation_id == operation_id
            )
        )
        return result.scalars().first()

    async def is_operation_duplicate(
        self,
        operation_id: str,
        db: AsyncSession
    ) -> bool:
        """检查操作是否为重复操作"""
        existing_transaction = await self._check_duplicate_operation(operation_id, db)
        return existing_transaction is not None

    async def get_operation_result(
        self,
        operation_id: str,
        db: AsyncSession
    ) -> Optional[PointTransaction]:
        """获取已执行操作的结果"""
        return await self._check_duplicate_operation(operation_id, db)
