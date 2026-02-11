"""
Points system package.

This package splits the formerly monolithic point_service.py (2,583 lines)
into focused modules organized by responsibility:

- common.py           - Account management, settings, retry logic (~150 lines)
- validation_service.py - Balance validation and constraints (~190 lines)
- transaction_service.py - Core add/consume points operations (~380 lines)
- invitation_service.py  - Invitation code system (~100 lines)
- checkin_service.py     - Daily check-in logic (~80 lines)
- calculation_service.py - Case points, unlocking, recharge (~240 lines)
- integrity_service.py   - System integrity checks and repair (~380 lines)
- enhanced_operations.py - Atomic ops, rollback validation, health (~400 lines)

Usage:
    from app.services.points import point_service

    # All methods available exactly as before
    await point_service.add_points(...)
    await point_service.consume_points(...)
"""

from app.services.points.transaction_service import TransactionService
from app.services.points.invitation_service import InvitationMixin
from app.services.points.checkin_service import CheckinMixin
from app.services.points.calculation_service import CasePointsMixin
from app.services.points.integrity_service import IntegrityMixin
from app.services.points.enhanced_operations import EnhancedOperationsMixin


class PointService(
    TransactionService,      # add_points, consume_points, get_transactions
    InvitationMixin,         # generate/get/use invitation codes
    CheckinMixin,            # daily_checkin, check_today_checkin
    CasePointsMixin,         # case token consumption, unlocking, recharge
    IntegrityMixin,          # system integrity verification and repair
    EnhancedOperationsMixin, # atomic ops, rollback validation, health
):
    """
    积分服务 - Unified points service composing all sub-modules.

    This class uses mixins to compose all points functionality into a single
    service instance, maintaining the same public API as the original monolithic
    point_service.py while organizing code into focused, testable modules.
    """
    pass


# 单例服务实例 - backward compatible
point_service = PointService()

__all__ = ["PointService", "point_service"]
