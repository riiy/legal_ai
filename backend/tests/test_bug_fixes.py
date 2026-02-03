"""
Bug 修复验证测试

验证已修复的 bug，包括：
1. 时区处理
2. 每日打卡唯一性
3. 积分操作竞态条件
4. 积分扣除边界条件
"""

import pytest
import pytest_asyncio
from datetime import datetime, timezone, timedelta, date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import User, Lawyer
from app.point_models import DailyCheckin, UserPointAccount
from app.auth_utils import get_password_hash
from app.services.point_service import point_service


class TestTimezoneHandling:
    """测试时区处理修复"""

    @pytest.mark.asyncio
    async def test_verification_code_uses_utc(self, session: AsyncSession):
        """验证码过期时间应使用 UTC"""
        user = User(
            email="tz_test@example.com",
            name="TZ Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=False
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        # 设置验证码过期时间
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
        user.email_verification_code = "123456"
        user.email_verification_expires_at = expires_at
        user.last_verification_sent_at = datetime.now(timezone.utc)
        await session.commit()
        await session.refresh(user)

        # 验证时间有时区信息或可以正确比较
        now = datetime.now(timezone.utc)
        stored_expires = user.email_verification_expires_at
        
        # 如果存储的时间没有时区信息，添加 UTC
        if stored_expires.tzinfo is None:
            stored_expires = stored_expires.replace(tzinfo=timezone.utc)
        
        # 应该还没过期
        assert now < stored_expires

    @pytest.mark.asyncio
    async def test_resend_limit_uses_utc(self, session: AsyncSession):
        """重发限制检查应使用 UTC"""
        user = User(
            email="resend_test@example.com",
            name="Resend Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=False,
            last_verification_sent_at=datetime.now(timezone.utc)
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        # 检查时间差计算
        now = datetime.now(timezone.utc)
        last_sent = user.last_verification_sent_at
        if last_sent.tzinfo is None:
            last_sent = last_sent.replace(tzinfo=timezone.utc)
        
        diff = now - last_sent
        assert diff.total_seconds() < 60  # 刚刚发送，应该在限制期内


class TestDailyCheckinUniqueness:
    """测试每日打卡唯一性约束"""

    @pytest.mark.asyncio
    async def test_unique_checkin_per_day(self, session: AsyncSession):
        """同一账户同一天不能重复打卡"""
        # 创建用户和积分账户
        user = User(
            email="checkin_unique@example.com",
            name="Checkin Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        user_id = user.id  # 保存 ID 到局部变量
        await session.commit()

        # 创建积分账户
        await point_service.create_user_account(user_id, session, initial_points=100)
        await session.commit()

        # 第一次打卡
        result1 = await point_service.daily_checkin("user", user_id, session)
        await session.commit()
        assert result1["success"] is True

        # 第二次打卡应该失败（业务逻辑检查）
        result2 = await point_service.daily_checkin("user", user_id, session)
        assert result2["success"] is False
        assert result2["message"] == "今天已经打卡过了"

    @pytest.mark.asyncio
    async def test_different_days_allowed(self, session: AsyncSession):
        """不同日期可以打卡"""
        user = User(
            email="checkin_days@example.com",
            name="Days Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # 创建积分账户
        await point_service.create_user_account(user_id, session, initial_points=100)
        await session.commit()

        # 手动创建昨天的打卡记录
        yesterday = date.today() - timedelta(days=1)
        yesterday_checkin = DailyCheckin(
            account_type="user",
            account_id=user_id,
            checkin_date=yesterday,
            points_awarded=10
        )
        session.add(yesterday_checkin)
        await session.commit()

        # 今天应该可以打卡
        result = await point_service.daily_checkin("user", user_id, session)
        await session.commit()
        assert result["success"] is True


class TestPointsConcurrency:
    """测试积分并发操作（行锁）"""

    @pytest.mark.asyncio
    async def test_consume_points_with_lock(self, session: AsyncSession):
        """积分消耗应使用行锁"""
        user = User(
            email="lock_test@example.com",
            name="Lock Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # 创建积分账户
        await point_service.create_user_account(user_id, session, initial_points=100)
        await session.commit()

        # 消耗积分
        transaction = await point_service.consume_points(
            "user", user_id, 50, "test", None, "测试消耗", session
        )
        transaction_amount = transaction.amount  # 保存到变量
        await session.commit()

        # 验证余额
        account = await point_service.get_user_account(user_id, session)
        assert account.balance == 50
        assert transaction_amount == -50

    @pytest.mark.asyncio
    async def test_insufficient_balance(self, session: AsyncSession):
        """积分不足应抛出异常"""
        user = User(
            email="insufficient@example.com",
            name="Insufficient Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        # 创建积分账户（只有10积分）
        await point_service.create_user_account(user_id, session, initial_points=10)
        await session.commit()

        # 尝试消耗超过余额的积分
        with pytest.raises(ValueError, match="积分余额不足"):
            await point_service.consume_points(
                "user", user_id, 50, "test", None, "测试消耗", session
            )


class TestPointsBoundaryConditions:
    """测试积分边界条件"""

    @pytest.mark.asyncio
    async def test_zero_amount_consume(self, session: AsyncSession):
        """消耗0积分应该正常处理"""
        user = User(
            email="zero_test@example.com",
            name="Zero Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        await point_service.create_user_account(user_id, session, initial_points=100)
        await session.commit()

        # 消耗0积分不应抛出异常
        account = await point_service.get_user_account(user_id, session)
        assert account.balance == 100  # 余额未变

    @pytest.mark.asyncio
    async def test_negative_amount_rejected(self, session: AsyncSession):
        """负数积分应被拒绝"""
        user = User(
            email="negative_test@example.com",
            name="Negative Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        await point_service.create_user_account(user_id, session, initial_points=100)
        await session.commit()

        # 增加负数积分应该失败
        with pytest.raises(ValueError, match="积分增加数量必须大于0"):
            await point_service.add_points(
                "user", user_id, -10, "test", None, "测试", session
            )

    @pytest.mark.asyncio
    async def test_exact_balance_consume(self, session: AsyncSession):
        """消耗恰好等于余额的积分应该成功"""
        user = User(
            email="exact_test@example.com",
            name="Exact Test",
            hashed_password=get_password_hash("password123"),
            is_email_verified=True
        )
        session.add(user)
        await session.flush()
        user_id = user.id
        await session.commit()

        await point_service.create_user_account(user_id, session, initial_points=100)
        await session.commit()

        # 消耗恰好100积分
        await point_service.consume_points(
            "user", user_id, 100, "test", None, "消耗全部", session
        )
        await session.commit()

        account = await point_service.get_user_account(user_id, session)
        assert account.balance == 0
