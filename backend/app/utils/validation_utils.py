"""
Validation utility functions.
"""

from typing import Type
from app.core.enums import UserRole
from app.core.exceptions import InvalidRoleError


def get_model_by_role(role: str) -> Type:
    """
    Get SQLAlchemy model class by role.

    Args:
        role: "user", "lawyer", or "admin"

    Returns:
        User, Lawyer, or Admin model class

    Raises:
        InvalidRoleError: If role is not valid

    Example:
        model = get_model_by_role("user")  # Returns User class
    """
    from app.models import User, Lawyer, Admin

    if role == UserRole.USER.value:
        return User
    elif role == UserRole.LAWYER.value:
        return Lawyer
    elif role == UserRole.ADMIN.value:
        return Admin
    else:
        raise InvalidRoleError()
