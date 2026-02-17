"""
Security utilities for authentication and authorization.

Moved from app/auth_utils.py to centralize security infrastructure.
"""

from datetime import UTC, datetime, timedelta

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt  # type: ignore[import-untyped]
from passlib.context import CryptContext  # type: ignore[import-untyped]
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models import Admin, Lawyer, User

# Password hashing configuration
# Using Argon2 as the default scheme to avoid bcrypt's 72-byte limit
pwd_context = CryptContext(schemes=["argon2", "bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.

    Args:
        plain_password: The plain text password to verify
        hashed_password: The hashed password to compare against

    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password using Argon2.

    Args:
        password: The plain text password to hash

    Returns:
        The hashed password
    """
    return pwd_context.hash(password)


# JWT Configuration
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token.

    Args:
        data: The data to encode in the token (typically {"sub": email, "role": role})
        expires_delta: Optional custom expiration time

    Returns:
        The encoded JWT token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(hours=24)  # 24 hours default
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


async def get_current_user_from_token(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    """
    Decode JWT token and retrieve the current user/lawyer/admin.

    Args:
        token: The JWT token from the request
        db: Database session

    Returns:
        User, Lawyer, or Admin instance

    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        role: str = payload.get("role")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    if role == "user":
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalars().first()
        if user is None:
            raise credentials_exception
        return user
    elif role == "lawyer":
        result = await db.execute(select(Lawyer).where(Lawyer.email == email))
        lawyer = result.scalars().first()
        if lawyer is None:
            raise credentials_exception
        return lawyer
    elif role == "admin":
        result = await db.execute(select(Admin).where(Admin.email == email))
        admin = result.scalars().first()
        if admin is None:
            raise credentials_exception
        return admin
    else:
        raise credentials_exception


async def get_current_user(current_user=Depends(get_current_user_from_token)) -> User:
    """
    Get the current user (must be User role).

    Args:
        current_user: The authenticated user from token

    Returns:
        User instance

    Raises:
        HTTPException: If not authorized as user
    """
    if isinstance(current_user, User):
        return current_user
    raise HTTPException(status_code=403, detail="Not authorized as user")


async def get_current_lawyer(current_user=Depends(get_current_user_from_token)) -> Lawyer:
    """
    Get the current lawyer (must be Lawyer role).

    Args:
        current_user: The authenticated user from token

    Returns:
        Lawyer instance

    Raises:
        HTTPException: If not authorized as lawyer
    """
    if isinstance(current_user, Lawyer):
        return current_user
    raise HTTPException(status_code=403, detail="Not authorized as lawyer")


async def get_current_admin(current_user=Depends(get_current_user_from_token)) -> Admin:
    """
    Get the current admin (must be Admin role).

    Args:
        current_user: The authenticated user from token

    Returns:
        Admin instance

    Raises:
        HTTPException: If not authorized as admin
    """
    if isinstance(current_user, Admin):
        return current_user
    raise HTTPException(status_code=403, detail="Not authorized as admin")
