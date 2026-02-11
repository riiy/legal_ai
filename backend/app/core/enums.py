"""
Core enumerations used throughout the application.
"""

from enum import Enum


class UserRole(str, Enum):
    """User role types in the system."""
    USER = "user"
    LAWYER = "lawyer"
    ADMIN = "admin"


class CaseStatus(str, Enum):
    """Case lifecycle states."""
    DRAFT = "draft"
    SUBMITTED = "submitted"
    NEW = "new"
    VIEWED = "viewed"
    UNLOCKED = "unlocked"


class InviterType(str, Enum):
    """Types of inviters in the invitation system."""
    USER = "user"
    LAWYER = "lawyer"


class LeadStatus(str, Enum):
    """Lawyer lead states."""
    NEW = "new"
    VIEWED = "viewed"
    UNLOCKED = "unlocked"


class FeedbackStatus(str, Enum):
    """Feedback states."""
    NEW = "new"
    READ = "read"
    ARCHIVED = "archived"


class EmailLogStatus(str, Enum):
    """Email sending status."""
    SENT = "sent"
    FAILED = "failed"
    RETRYING = "retrying"


class PointTransactionType(str, Enum):
    """Point transaction types."""
    REGISTER = "register"
    CHECKIN = "checkin"
    INVITE = "invite"
    INVITED = "invited"
    CASE_ANALYSIS = "case_analysis"
    CASE_UNLOCK = "case_unlock"
    ADMIN_ADJUST = "admin_adjust"
