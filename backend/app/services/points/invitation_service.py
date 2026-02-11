"""
Invitation system for the points economy.

Handles invitation code generation, validation, usage, and reward distribution.
"""

from typing import Optional, Literal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.point_models import InvitationCode, InvitationUsage


class InvitationMixin:
    """Mixin providing invitation code functionality."""

    async def generate_invitation_code(
        self,
        inviter_type: Literal["user", "lawyer"],
        inviter_id: str,
        invitee_type: Literal["user", "lawyer"],
        db: AsyncSession
    ) -> InvitationCode:
        """生成邀请码（每个用户/律师只有一个）"""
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
            invitee_type="any",
            points_awarded=0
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

        if invitee_type == "lawyer":
            points = await self._get_setting("lawyer_invite_points", db)
        else:
            points = await self._get_setting("user_invite_points", db)

        usage = InvitationUsage(
            invitation_code=code,
            invitee_type=invitee_type,
            invitee_id=invitee_id,
            points_awarded=points
        )
        db.add(usage)

        await self.add_points(
            invitation.inviter_type,
            invitation.inviter_id,
            points,
            "invite",
            code,
            f"邀请{'律师' if invitee_type == 'lawyer' else '用户'}成功",
            db,
            operation_id=f"invite_{code}_{invitee_id}"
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
