"""
Core enumerations used throughout the application.
"""

from enum import StrEnum


class UserRole(StrEnum):
    """User role types in the system."""

    USER = "user"
    LAWYER = "lawyer"
    ADMIN = "admin"


class CaseStatus(StrEnum):
    """Case lifecycle states."""

    DRAFT = "draft"
    SUBMITTED = "submitted"
    NEW = "new"
    VIEWED = "viewed"
    UNLOCKED = "unlocked"


class InviterType(StrEnum):
    """Types of inviters in the invitation system."""

    USER = "user"
    LAWYER = "lawyer"


class LeadStatus(StrEnum):
    """Lawyer lead states."""

    NEW = "new"
    VIEWED = "viewed"
    UNLOCKED = "unlocked"


class FeedbackStatus(StrEnum):
    """Feedback states."""

    NEW = "new"
    READ = "read"
    ARCHIVED = "archived"


class EmailLogStatus(StrEnum):
    """Email sending status."""

    SENT = "sent"
    FAILED = "failed"
    RETRYING = "retrying"


class PointTransactionType(StrEnum):
    """Point transaction types."""

    REGISTER = "register"
    CHECKIN = "checkin"
    INVITE = "invite"
    INVITED = "invited"
    CASE_ANALYSIS = "case_analysis"
    CASE_UNLOCK = "case_unlock"
    ADMIN_ADJUST = "admin_adjust"
