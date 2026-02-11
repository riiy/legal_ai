"""
Backward compatibility shim for point_service.

All functionality has been moved to app.services.points package.
This file re-exports the singleton so existing imports continue to work.
"""

from app.services.points import PointService, point_service  # noqa: F401
