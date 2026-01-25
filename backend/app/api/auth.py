
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserLogin, AuthResponse, UserResponse
from app.auth_utils import get_password_hash, verify_password, create_access_token, get_current_user
from app.services.point_service import point_service

router = APIRouter(prefix="/auth", tags=["auth"])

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
        if invitation.status != "pending":
            raise HTTPException(status_code=400, detail="邀请码已被使用")
        if invitation.invitee_type != "user":
            raise HTTPException(status_code=400, detail="此邀请码不适用于用户注册")

    hashed_password = get_password_hash(user.password)
    new_user = User(email=user.email, name=user.name, hashed_password=hashed_password)
    db.add(new_user)
    await db.flush()  # 获取新用户ID

    # 创建积分账户并赠送初始积分
    await point_service.create_user_account(new_user.id, db, initial_points=0)
    await point_service.add_points(
        "user", new_user.id,
        point_service.USER_REGISTER_POINTS,
        "register", new_user.id,
        "新用户注册赠送",
        db
    )

    # 如果有邀请码，处理邀请奖励
    if invitation_code:
        await point_service.use_invitation_code(invitation_code, new_user.id, "user", db)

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
    
    access_token = create_access_token(data={"sub": user.email, "role": "user"})
    
    return {
        "user": user,
        "session": {"access_token": access_token, "token_type": "bearer"}
    }

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

