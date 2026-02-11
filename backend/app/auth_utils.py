"""
Backward compatibility shim for auth_utils.

All functionality has been moved to app.core.security.
This file re-exports everything so existing imports continue to work.
"""

from app.core.security import (  # noqa: F401
    pwd_context,
    verify_password,
    get_password_hash,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    oauth2_scheme,
    get_current_user_from_token,
    get_current_user,
    get_current_lawyer,
    get_current_admin,
)
