"""Admin authentication endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Admin
from app.schemas import AdminLogin, AdminResponse, AdminAuthResponse
from app.core.security import verify_password, create_access_token, get_current_admin
from app.core.messages import INVALID_CREDENTIALS

router = APIRouter()


@router.post("/auth/login", response_model=AdminAuthResponse)
async def login_admin(credentials: AdminLogin, db: AsyncSession = Depends(get_db)):
    """Admin login endpoint."""
    result = await db.execute(select(Admin).where(Admin.email == credentials.email))
    admin = result.scalars().first()

    if not admin or not verify_password(credentials.password, admin.hashed_password):
        raise HTTPException(status_code=401, detail=INVALID_CREDENTIALS)

    access_token = create_access_token(data={"sub": admin.email, "role": "admin"})

    return {
        "admin": admin,
        "session": {"access_token": access_token, "token_type": "bearer"}
    }


@router.get("/auth/me", response_model=AdminResponse)
async def read_admin_me(current_admin: Admin = Depends(get_current_admin)):
    """Get current admin info."""
    return current_admin
