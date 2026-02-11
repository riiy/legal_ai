"""
DateTime utility functions for consistent timezone handling.
"""

from datetime import datetime, timezone, timedelta
from typing import Optional


def ensure_utc_aware(dt: datetime) -> datetime:
    """
    Ensure datetime is UTC-aware.

    Args:
        dt: Datetime that may be naive or aware

    Returns:
        UTC-aware datetime

    Example:
        dt_aware = ensure_utc_aware(some_datetime)
    """
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def is_within_cooldown(
    last_time: Optional[datetime],
    cooldown_seconds: int
) -> bool:
    """
    Check if action is within cooldown period.

    Args:
        last_time: Last time the action was performed (can be None)
        cooldown_seconds: Cooldown duration in seconds

    Returns:
        True if still in cooldown, False if cooldown expired or never executed

    Example:
        if is_within_cooldown(user.last_verification_sent_at, 60):
            raise HTTPException(429, "请求过于频繁")
    """
    if last_time is None:
        return False
    now = datetime.now(timezone.utc)
    last_time_aware = ensure_utc_aware(last_time)
    return (now - last_time_aware) < timedelta(seconds=cooldown_seconds)
