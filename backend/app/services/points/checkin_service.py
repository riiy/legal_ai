"""
Daily check-in logic for the points economy.

Handles check-in status verification and point rewards for daily check-ins.
"""

from datetime import date
from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.point_models import DailyCheckin


class CheckinMixin:
    """Mixin providing daily check-in functionality."""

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

        if await self.check_today_checkin(account_type, account_id, db):
            return {
                "success": False,
                "points_awarded": 0,
                "message": "今天已经打卡过了",
                "today_checked": True
            }

        points_awarded = await self._get_setting("daily_checkin_points", db)

        checkin = DailyCheckin(
            account_type=account_type,
            account_id=account_id,
            checkin_date=today,
            points_awarded=points_awarded
        )
        db.add(checkin)

        await self.add_points(
            account_type,
            account_id,
            points_awarded,
            "checkin",
            str(today),
            "每日打卡",
            db,
            operation_id=f"checkin_{account_type}_{account_id}_{today}"
        )

        return {
            "success": True,
            "points_awarded": points_awarded,
            "message": f"打卡成功！获得{points_awarded}积分",
            "today_checked": True
        }
