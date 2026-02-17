import random
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.business_rules import (
    VERIFICATION_CODE_COOLDOWN_SECONDS,
    VERIFICATION_CODE_EXPIRY_MINUTES,
)
from app.core.messages import (
    ACCOUNT_NOT_FOUND,
    CAPTCHA_FAILED,
    EMAIL_ALREADY_VERIFIED,
    INVALID_ROLE,
    RATE_LIMIT_DAILY,
    RATE_LIMIT_EXCEEDED,
    VERIFICATION_CODE_EXPIRED,
    VERIFICATION_CODE_INVALID,
    VERIFICATION_CODE_SENT,
    VERIFICATION_SUCCESS,
)
from app.core.security import (
    get_current_user,
)
from app.database import get_db
from app.models import User
from app.schemas import (
    AuthResponse,
    UserCreate,
    UserLogin,
    UserResponse,
    VerificationRequest,
    VerificationVerify,
)
from app.services.auth_service import login_account, register_account
from app.services.captcha_service import validate_captcha
from app.services.email_service import send_verification_email
from app.services.rate_limit_service import check_rate_limit
from app.utils.datetime_utils import ensure_utc_aware, is_within_cooldown
from app.utils.validation_utils import get_model_by_role

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/request-verification")
async def request_verification(request_data: VerificationRequest, request: Request, db: AsyncSession = Depends(get_db)):
    ip_address = request.client.host if request.client else "unknown"

    # Check IP rate limit (10 per day)
    if not await check_rate_limit(ip_address, db):
        raise HTTPException(status_code=429, detail=RATE_LIMIT_DAILY)

    # CAPTCHA validation
    if not await validate_captcha(request_data.captcha_token or ""):
        raise HTTPException(status_code=400, detail=CAPTCHA_FAILED)

    # Determine model based on role
    try:
        model = get_model_by_role(request_data.role)
    except Exception:
        raise HTTPException(status_code=400, detail=INVALID_ROLE)

    # Find account
    result = await db.execute(select(model).where(model.email == request_data.email))  # type: ignore
    account = result.scalars().first()
    if not account:
        raise HTTPException(status_code=404, detail=ACCOUNT_NOT_FOUND)

    if account.is_email_verified:
        return {"message": EMAIL_ALREADY_VERIFIED}

    # Check resend limit (60s)
    if is_within_cooldown(account.last_verification_sent_at, VERIFICATION_CODE_COOLDOWN_SECONDS):
        raise HTTPException(status_code=429, detail=RATE_LIMIT_EXCEEDED)

    # Generate 6-digit code
    code = "".join([str(random.randint(0, 9)) for _ in range(6)])
    expires_at = datetime.now(UTC) + timedelta(minutes=VERIFICATION_CODE_EXPIRY_MINUTES)

    # Update account
    account.email_verification_code = code
    account.email_verification_expires_at = expires_at
    account.last_verification_sent_at = datetime.now(UTC)

    email = account.email
    await db.commit()

    # Send Email
    await send_verification_email(email, code, db=db)

    return {"message": VERIFICATION_CODE_SENT}


@router.post("/verify-code")
async def verify_code(request_data: VerificationVerify, db: AsyncSession = Depends(get_db)):
    # Determine model based on role
    try:
        model = get_model_by_role(request_data.role)
    except Exception:
        raise HTTPException(status_code=400, detail=INVALID_ROLE)

    # Find account
    result = await db.execute(select(model).where(model.email == request_data.email))  # type: ignore
    account = result.scalars().first()
    if not account:
        raise HTTPException(status_code=404, detail=ACCOUNT_NOT_FOUND)

    if account.is_email_verified:
        return {"message": EMAIL_ALREADY_VERIFIED}

    # Check code
    if not account.email_verification_code or account.email_verification_code != request_data.code:
        raise HTTPException(status_code=400, detail=VERIFICATION_CODE_INVALID)

    # Check expiration
    now = datetime.now(UTC)
    expires_at = ensure_utc_aware(account.email_verification_expires_at)
    if now > expires_at:
        raise HTTPException(status_code=400, detail=VERIFICATION_CODE_EXPIRED)

    # Mark as verified
    account.is_email_verified = True
    account.email_verification_code = None
    account.email_verification_expires_at = None
    await db.commit()

    return {"message": VERIFICATION_SUCCESS}


@router.post("/register", response_model=AuthResponse)
async def register(
    user: UserCreate,
    db: AsyncSession = Depends(get_db),
    invitation_code: str | None = Query(None, description="邀请码"),
):
    new_user, access_token = await register_account(
        role="user",
        email=user.email,
        password=user.password,
        name=user.name,
        invitation_code=invitation_code,
        db=db,
    )

    return {"user": new_user, "session": {"access_token": access_token, "token_type": "bearer"}}


@router.post("/login", response_model=AuthResponse)
async def login(user_credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    return await login_account(
        role="user",
        email=user_credentials.email,
        password=user_credentials.password,
        db=db,
    )


@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
