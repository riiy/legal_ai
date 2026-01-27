
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.database import get_db
from app.models import Lawyer
from app.schemas import LawyerCreate, LawyerLogin, LawyerUpdate, LawyerResponse, AuthResponse
from app.auth_utils import get_password_hash, verify_password, create_access_token, get_current_lawyer
from app.services.point_service import point_service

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
        if invitation.status != "pending":
            raise HTTPException(status_code=400, detail="邀请码已被使用")
        if invitation.invitee_type != "lawyer":
            raise HTTPException(status_code=400, detail="此邀请码不适用于律师注册")
    
    hashed_password = get_password_hash(lawyer.password)
    new_lawyer = Lawyer(
        email=lawyer.email,
        name=lawyer.name,
        hashed_password=hashed_password,
        law_firm=lawyer.law_firm,
        license_number=lawyer.license_number,
        specialties=lawyer.specialties,
        phone=lawyer.phone
    )
    db.add(new_lawyer)
    await db.flush()  # 获取新律师ID

    # 创建积分账户并赠送初始积分
    await point_service.create_lawyer_account(new_lawyer.id, db, initial_points=0)
    await point_service.add_points(
        "lawyer", new_lawyer.id,
        point_service.LAWYER_REGISTER_POINTS,
        "register", new_lawyer.id,
        "新律师注册赠送",
        db
    )

    # 如果有邀请码，处理邀请奖励
    if invitation_code:
        await point_service.use_invitation_code(invitation_code, new_lawyer.id, "lawyer", db)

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
    request: dict,  # Simplification, ideally use a Pydantic model
    db: AsyncSession = Depends(get_db)
):
    specialty = request.get("specialty")
    # Simple logic: filter by specialty if provided
    query = select(Lawyer)
    if specialty:
        # In a real app, use JSON containment or text search
        # For now, simplistic filtering if specialties is a list of strings
        # But SQLite/Postgres JSON handling differs. 
        # Let's assume we fetch all and filter in python for MVP or if dataset is small
        pass
    
    result = await db.execute(query)
    lawyers = result.scalars().all()
    
    # Filter in memory for MVP ease with JSON fields
    if specialty:
        filtered_lawyers = [l for l in lawyers if specialty in l.specialties]
        if filtered_lawyers:
            return filtered_lawyers
    
    # If no match or no specialty, return top rated
    return sorted(lawyers, key=lambda x: x.rating, reverse=True)[:5]

# Public endpoint (mounted at /lawyers in main.py, but here we define logic)
# To keep structure clean, lets define a separate function or router for public lawyers if needed.
# For now, I will add a separate router for public endpoints or just mount this one carefully.
# Given the requirement, I will add it here but with a different path prefix logic in main.py or just use absolute path in router
