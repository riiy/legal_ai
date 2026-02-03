
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import random
from datetime import datetime, timedelta, timezone
from app.database import get_db
from app.models import User, Lawyer
from app.schemas import UserCreate, UserLogin, AuthResponse, UserResponse, VerificationRequest, VerificationVerify
from app.auth_utils import get_password_hash, verify_password, create_access_token, get_current_user
from app.services.point_service import point_service
from app.services.rate_limit_service import check_rate_limit
from app.services.email_service import send_verification_email
from app.services.captcha_service import validate_captcha

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/request-verification")
async def request_verification(
    request_data: VerificationRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    ip_address = request.client.host
    
    # Check IP rate limit (10 per day)
    if not await check_rate_limit(ip_address, db):
        raise HTTPException(status_code=429, detail="今日请求次数已达上限")
    
    # CAPTCHA validation
    if not await validate_captcha(request_data.captcha_token):
        raise HTTPException(status_code=400, detail="人机验证失败")

    # Determine model based on role
    if request_data.role == "user":
        model = User
    elif request_data.role == "lawyer":
        model = Lawyer
    else:
        raise HTTPException(status_code=400, detail="无效的角色")

    # Find account
    result = await db.execute(select(model).where(model.email == request_data.email))
    account = result.scalars().first()
    if not account:
        raise HTTPException(status_code=404, detail="未找到该账号")
    
    if account.is_email_verified:
        return {"message": "邮箱已验证"}

    # Check resend limit (60s)
    if account.last_verification_sent_at:
        # Ensure we are comparing offset-aware or offset-naive consistently
        now = datetime.now(timezone.utc)
        last_sent = account.last_verification_sent_at.replace(tzinfo=timezone.utc) if account.last_verification_sent_at.tzinfo is None else account.last_verification_sent_at
        if now - last_sent < timedelta(seconds=60):
            raise HTTPException(status_code=429, detail="请求过于频繁，请在60秒后再试")

    # Generate 6-digit code
    code = "".join([str(random.randint(0, 9)) for _ in range(6)])
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    # Update account
    account.email_verification_code = code
    account.email_verification_expires_at = expires_at
    account.last_verification_sent_at = datetime.now(timezone.utc)
    
    email = account.email
    await db.commit()

    # Send Email
    await send_verification_email(email, code, db=db)

    return {"message": "验证码已发送"}

@router.post("/verify-code")
async def verify_code(
    request_data: VerificationVerify,
    db: AsyncSession = Depends(get_db)
):
    # Determine model based on role
    if request_data.role == "user":
        model = User
    elif request_data.role == "lawyer":
        model = Lawyer
    else:
        raise HTTPException(status_code=400, detail="无效的角色")

    # Find account
    result = await db.execute(select(model).where(model.email == request_data.email))
    account = result.scalars().first()
    if not account:
        raise HTTPException(status_code=404, detail="未找到该账号")

    if account.is_email_verified:
        return {"message": "邮箱已验证"}

    # Check code
    if not account.email_verification_code or account.email_verification_code != request_data.code:
        raise HTTPException(status_code=400, detail="验证码错误")

    # Check expiration
    now = datetime.now(timezone.utc)
    expires_at = account.email_verification_expires_at.replace(tzinfo=timezone.utc) if account.email_verification_expires_at.tzinfo is None else account.email_verification_expires_at
    if now > expires_at:
        raise HTTPException(status_code=400, detail="验证码已过期")

    # Mark as verified
    account.is_email_verified = True
    account.email_verification_code = None
    account.email_verification_expires_at = None
    await db.commit()

    return {"message": "验证成功"}

@router.post("/register", response_model=AuthResponse)
async def register(
    user: UserCreate,
    db: AsyncSession = Depends(get_db),
    invitation_code: Optional[str] = Query(None, description="邀请码")
):
    result = await db.execute(select(User).where(User.email == user.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="该邮箱已被注册")

    # 如果有邀请码，验证它
    if invitation_code:
        invitation = await point_service.get_invitation_code(invitation_code, db)
        if not invitation:
            raise HTTPException(status_code=400, detail="邀请码无效")

    hashed_password = get_password_hash(user.password)
    new_user = User(email=user.email, name=user.name, hashed_password=hashed_password)
    db.add(new_user)
    await db.flush()  # 获取新用户ID

    # 创建积分账户并赠送初始积分
    await point_service.create_user_account(new_user.id, db, initial_points=0)
    reg_points = await point_service.get_user_register_points(db)
    
    try:
        await point_service.add_points(
            "user", new_user.id,
            reg_points,
            "register", new_user.id,
            "新用户注册赠送",
            db
        )
    except Exception as e:
        # If points operation fails, still allow registration but log the error
        import logging
        logging.error(f"Failed to add registration points for user {new_user.id}: {str(e)}")
        # Continue with registration - points can be added later if needed

    # 如果有邀请码，处理邀请奖励
    if invitation_code:
        try:
            await point_service.use_invitation_code(invitation_code, new_user.id, "user", db)
        except Exception as e:
            # If invitation code processing fails, log but don't fail registration
            import logging
            logging.error(f"Failed to process invitation code {invitation_code} for user {new_user.id}: {str(e)}")
            # Continue with registration - invitation rewards can be processed later if needed

    await db.commit()
    await db.refresh(new_user)
    
    access_token = create_access_token(data={"sub": new_user.email, "role": "user"})
    
    return {
        "user": new_user,
        "session": {"access_token": access_token, "token_type": "bearer"}
    }

@router.post("/login", response_model=AuthResponse)
async def login(user_credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user_credentials.email))
    user = result.scalars().first()
    
    if not user or not verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    
    if not user.is_email_verified:
        raise HTTPException(status_code=403, detail="请先验证邮箱")
    
    access_token = create_access_token(data={"sub": user.email, "role": "user"})
    
    return {
        "user": user,
        "session": {"access_token": access_token, "token_type": "bearer"}
    }

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

