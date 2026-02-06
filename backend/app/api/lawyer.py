from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.database import get_db
from app.models import Lawyer, LawyerClassicCase, Case
from app.schemas import (
    LawyerCreate,
    LawyerUpdate,
    LawyerResponse,
    LawyerLogin,
    RecommendRequest,
    AuthResponse,
    LawyerClassicCaseCreate,
    LawyerClassicCaseUpdate,
    LawyerClassicCaseResponse
)
from app.auth_utils import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_lawyer
)
from app.services.point_service import point_service
from app.services.recommendation_service import RecommendationService
from app.utils.ip_utils import get_location_from_ip

router = APIRouter(prefix="/lawyer", tags=["lawyer"])

@router.post("/auth/register", response_model=AuthResponse)
async def register_lawyer(
    lawyer: LawyerCreate,
    db: AsyncSession = Depends(get_db),
    invitation_code: Optional[str] = Query(None, description="邀请码")
):
    result = await db.execute(select(Lawyer).where(Lawyer.email == lawyer.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="该邮箱已被注册")

    # 如果有邀请码，验证它
    if invitation_code:
        invitation = await point_service.get_invitation_code(invitation_code, db)
        if not invitation:
            raise HTTPException(status_code=400, detail="邀请码无效")
    
    hashed_password = get_password_hash(lawyer.password)
    new_lawyer = Lawyer(
        email=lawyer.email,
        name=lawyer.name or "",
        hashed_password=hashed_password,
        law_firm=lawyer.law_firm or "",
        license_number=lawyer.license_number or "",
        specialties=lawyer.specialties or [],
        phone=lawyer.phone or ""
    )
    db.add(new_lawyer)
    await db.flush()  # 获取新律师ID

    # 创建积分账户并赠送初始积分
    await point_service.create_lawyer_account(new_lawyer.id, db, initial_points=0)
    reg_points = await point_service.get_lawyer_register_points(db)
    
    try:
        await point_service.add_points(
            "lawyer", new_lawyer.id,
            reg_points,
            "register", new_lawyer.id,
            "新律师注册赠送",
            db
        )
    except Exception as e:
        # If points operation fails, still allow registration but log the error
        import logging
        logging.error(f"Failed to add registration points for lawyer {new_lawyer.id}: {str(e)}")
        # Continue with registration - points can be added later if needed

    # 如果有邀请码，处理邀请奖励
    if invitation_code:
        try:
            await point_service.use_invitation_code(invitation_code, new_lawyer.id, "lawyer", db)
        except Exception as e:
            # If invitation code processing fails, log but don't fail registration
            import logging
            logging.error(f"Failed to process invitation code {invitation_code} for lawyer {new_lawyer.id}: {str(e)}")
            # Continue with registration - invitation rewards can be processed later if needed

    await db.commit()
    await db.refresh(new_lawyer)
    
    access_token = create_access_token(data={"sub": new_lawyer.email, "role": "lawyer"})
    
    return {
        "lawyer": new_lawyer,
        "session": {"access_token": access_token, "token_type": "bearer"}
    }

@router.post("/auth/login", response_model=AuthResponse)
async def login_lawyer(credentials: LawyerLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Lawyer).where(Lawyer.email == credentials.email))
    lawyer = result.scalars().first()
    
    if not lawyer or not verify_password(credentials.password, lawyer.hashed_password):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    
    if not lawyer.is_email_verified:
        raise HTTPException(status_code=403, detail="请先验证邮箱")
    
    access_token = create_access_token(data={"sub": lawyer.email, "role": "lawyer"})
    
    return {
        "lawyer": lawyer,
        "session": {"access_token": access_token, "token_type": "bearer"}
    }

@router.get("/auth/me", response_model=LawyerResponse)
async def read_lawyer_me(current_lawyer: Lawyer = Depends(get_current_lawyer)):
    return current_lawyer

@router.put("/profile", response_model=LawyerResponse)
async def update_lawyer_profile(
    update_data: LawyerUpdate, 
    current_lawyer: Lawyer = Depends(get_current_lawyer),
    db: AsyncSession = Depends(get_db)
):
    # Only update provided fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(current_lawyer, key, value)
    
    db.add(current_lawyer)
    await db.commit()
    await db.refresh(current_lawyer)
    return current_lawyer

@router.post("/recommend", response_model=List[LawyerResponse])
async def recommend_lawyers(
    request: RecommendRequest,
    req: Request,
    db: AsyncSession = Depends(get_db)
):
    # 如果请求中未包含位置信息，尝试通过 IP 获取
    if not request.user_location:
         # 获取客户端真实 IP（考虑反向代理）
         client_ip = req.client.host
         forwarded = req.headers.get("X-Forwarded-For")
         if forwarded:
             client_ip = forwarded.split(",")[0].strip()
         
         location = await get_location_from_ip(client_ip)
         if location:
             request.user_location = location
             
    return await RecommendationService.get_recommendations(db, request)

# Public endpoint (mounted at /lawyers in main.py, but here we define logic)
# To keep structure clean, lets define a separate function or router for public lawyers if needed.
# For now, I will add a separate router for public endpoints or just mount this one carefully.
# Given the requirement, I will add it here but with a different path prefix logic in main.py or just use absolute path in router
