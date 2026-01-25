
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.database import get_db
from app.models import Lawyer
from app.schemas import LawyerCreate, LawyerLogin, LawyerUpdate, LawyerResponse, AuthResponse
from app.auth_utils import get_password_hash, verify_password, create_access_token, get_current_lawyer

router = APIRouter(prefix="/lawyer", tags=["lawyer"])

@router.post("/auth/register", response_model=AuthResponse)
async def register_lawyer(lawyer: LawyerCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Lawyer).where(Lawyer.email == lawyer.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="该邮箱已被注册")
    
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

# Public endpoint (mounted at /lawyers in main.py, but here we define logic)
# To keep structure clean, lets define a separate function or router for public lawyers if needed.
# For now, I will add a separate router for public endpoints or just mount this one carefully.
# Given the requirement, I will add it here but with a different path prefix logic in main.py or just use absolute path in router
