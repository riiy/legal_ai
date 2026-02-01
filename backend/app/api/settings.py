from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.models import Admin
from app.auth_utils import get_current_admin
from app.services.settings_service import SettingsService
from app.setting_schemas import SystemSettingResponse, BulkSettingUpdate, SystemSettingLogResponse

router = APIRouter(prefix="/admin/settings", tags=["admin-settings"])

@router.get("", response_model=List[SystemSettingResponse])
async def get_settings(
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """List all system settings"""
    return await SettingsService.get_all_settings(db)

@router.put("", response_model=List[SystemSettingResponse])
async def update_settings(
    update_data: BulkSettingUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Bulk update system settings"""
    updates = {s.key: s.value for s in update_data.settings}
    
    # Optional: Log descriptions if provided? 
    # The current SettingsService.bulk_update logic is simple key-value.
    # We might want to enhance it to pass description/admin_id per setting or overall.
    # For now, let's just loop and call set_setting to handle logging properly.
    
    updated_settings = []
    for setting in update_data.settings:
        updated = await SettingsService.set_setting(
            db, 
            setting.key, 
            setting.value, 
            admin_id=current_admin.id,
            description=setting.description
        )
        updated_settings.append(updated)
        
    return updated_settings

@router.get("/logs", response_model=List[SystemSettingLogResponse])
async def get_setting_logs(
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Get system setting audit logs"""
    return await SettingsService.get_logs(db, limit, offset)
