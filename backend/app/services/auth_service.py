"""
Unified authentication service for user, lawyer, and admin registration/login.

This service consolidates common authentication logic that was previously
duplicated across user and lawyer endpoints.
"""

from typing import Optional, Tuple, Any, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException

from app.core.enums import UserRole
from app.core.exceptions import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    EmailNotVerifiedError,
    InvalidInvitationCodeError,
)
from app.core.security import get_password_hash, verify_password, create_access_token
from app.models import User, Lawyer
from app.services.point_service import point_service


async def register_account(
    role: str,
    email: str,
    password: str,
    name: str,
    invitation_code: Optional[str],
    db: AsyncSession,
    **extra_fields
) -> Tuple[Any, str]:
    """
    Register a new user or lawyer account.

    This function consolidates the registration logic that was previously
    duplicated in both user and lawyer registration endpoints.

    Args:
        role: "user" or "lawyer"
        email: Account email address
        password: Plain text password (will be hashed)
        name: User/lawyer name
        invitation_code: Optional invitation code for referral rewards
        db: Database session
        **extra_fields: Additional fields specific to User or Lawyer model
            For lawyers: law_firm, license_number, specialties, phone, etc.

    Returns:
        Tuple of (account_instance, access_token)

    Raises:
        EmailAlreadyExistsError: If email is already registered
        InvalidInvitationCodeError: If invitation code is invalid
    """
    # Determine model based on role
    if role == UserRole.USER.value:
        model = User
        initial_points = 0
        reg_points_getter = point_service.get_user_register_points
        account_creator = point_service.create_user_account
    elif role == UserRole.LAWYER.value:
        model = Lawyer
        initial_points = 0
        reg_points_getter = point_service.get_lawyer_register_points
        account_creator = point_service.create_lawyer_account
    else:
        raise HTTPException(status_code=400, detail="无效的角色")

    # Check if email already exists
    result = await db.execute(select(model).where(model.email == email))
    if result.scalars().first():
        raise EmailAlreadyExistsError()

    # Validate invitation code if provided
    if invitation_code:
        invitation = await point_service.get_invitation_code(invitation_code, db)
        if not invitation:
            raise InvalidInvitationCodeError()

    # Hash password and create account
    hashed_password = get_password_hash(password)
    account_data = {
        "email": email,
        "name": name,
        "hashed_password": hashed_password,
        **extra_fields
    }
    new_account = model(**account_data)
    db.add(new_account)
    await db.flush()  # Get new account ID

    # Create points account and grant registration points
    await account_creator(new_account.id, db, initial_points=initial_points)
    reg_points = await reg_points_getter(db)

    try:
        await point_service.add_points(
            role, new_account.id,
            reg_points,
            "register", new_account.id,
            f"新{role}注册赠送",
            db
        )
    except Exception as e:
        # If points operation fails, still allow registration but log the error
        import logging
        logging.error(f"Failed to add registration points for {role} {new_account.id}: {str(e)}")

    # Process invitation code if provided
    if invitation_code:
        try:
            await point_service.use_invitation_code(invitation_code, new_account.id, role, db)
        except Exception as e:
            # If invitation code processing fails, log but don't fail registration
            import logging
            logging.error(f"Failed to process invitation code {invitation_code} for {role} {new_account.id}: {str(e)}")

    await db.commit()
    await db.refresh(new_account)

    # Create access token
    access_token = create_access_token(data={"sub": new_account.email, "role": role})

    return new_account, access_token


async def login_account(
    role: str,
    email: str,
    password: str,
    db: AsyncSession
) -> Dict[str, Any]:
    """
    Login user or lawyer.

    Args:
        role: "user" or "lawyer"
        email: Account email address
        password: Plain text password
        db: Database session

    Returns:
        Dictionary with account and session info:
        {"user"|"lawyer": account, "session": {"access_token": ..., "token_type": "bearer"}}

    Raises:
        InvalidCredentialsError: If email or password is incorrect
        EmailNotVerifiedError: If email is not verified
    """
    # Determine model based on role
    if role == UserRole.USER.value:
        model = User
        account_key = "user"
    elif role == UserRole.LAWYER.value:
        model = Lawyer
        account_key = "lawyer"
    else:
        raise HTTPException(status_code=400, detail="无效的角色")

    # Find account
    result = await db.execute(select(model).where(model.email == email))
    account = result.scalars().first()

    # Verify credentials
    if not account or not verify_password(password, account.hashed_password):
        raise InvalidCredentialsError()

    # Check email verification
    if not account.is_email_verified:
        raise EmailNotVerifiedError()

    # Create access token
    access_token = create_access_token(data={"sub": account.email, "role": role})

    return {
        account_key: account,
        "session": {"access_token": access_token, "token_type": "bearer"}
    }
