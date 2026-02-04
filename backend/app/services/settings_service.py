from typing import Any, Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models import SystemSetting, SystemSettingLog
from app.database import SessionLocal
import logging

logger = logging.getLogger(__name__)

# Default values for fallback
DEFAULT_SETTINGS = {
    "user_registration_points": 100,
    "lawyer_registration_points": 1000,
    "user_invite_points": 50,
    "lawyer_invite_points": 200,
    "daily_checkin_points": 10,
    "case_comment_points": 10,    # Points for lawyer's first comment on a case
    "lawyer_recharge_rate": 100,  # 1 RMB = 100 Points
    "token_cost_ratio": 1000,     # 1 Point = 1000 Tokens
    "case_unlock_ratio": 0.5,     # 50% of case value
    "contact_unlock_ratio": 0.5,  # 50% of case value
}

class SettingsService:
    _cache: Dict[str, Any] = {}
    _cache_initialized = False

    @classmethod
    async def initialize_cache(cls, db: AsyncSession):
        """Load all settings into cache"""
        result = await db.execute(select(SystemSetting).where(SystemSetting.is_active == True))
        settings = result.scalars().all()
        cls._cache = {s.key: cls._cast_value(s.value, s.type) for s in settings}
        cls._cache_initialized = True
        logger.info("System settings cache initialized")

    @classmethod
    def _cast_value(cls, value: str, type_name: str) -> Any:
        try:
            if type_name == "int":
                return int(value)
            elif type_name == "float":
                return float(value)
            elif type_name == "bool":
                return value.lower() == "true"
            elif type_name == "json":
                import json
                return json.loads(value)
            return value
        except Exception as e:
            logger.error(f"Error casting setting value {value} to {type_name}: {e}")
            return value

    @classmethod
    async def get_setting(cls, key: str, default: Any = None, db: Optional[AsyncSession] = None) -> Any:
        """
        Get a setting value.
        1. Check cache.
        2. If not in cache and db provided, fetch from DB and update cache.
        3. Return default or fallback.
        """
        if not cls._cache_initialized and db:
             await cls.initialize_cache(db)

        if key in cls._cache:
            return cls._cache[key]
        
        # If not in cache, fallback to DEFAULT_SETTINGS
        if default is not None:
            return default
        
        return DEFAULT_SETTINGS.get(key)

    @classmethod
    async def set_setting(cls, db: AsyncSession, key: str, value: Any, admin_id: Optional[str] = None, description: str = None) -> SystemSetting:
        """
        Update or create a setting.
        Updates DB and Cache.
        Logs the change.
        """
        # Determine type
        type_name = "string"
        if isinstance(value, bool):
            type_name = "bool"
        elif isinstance(value, int):
            type_name = "int"
        elif isinstance(value, float):
            type_name = "float"
        elif isinstance(value, (dict, list)):
            type_name = "json"
            import json
            value = json.dumps(value)
        
        value_str = str(value)

        # Get old value for logging
        stmt = select(SystemSetting).where(SystemSetting.key == key)
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()
        
        old_value = existing.value if existing else None

        if existing:
            existing.value = value_str
            existing.type = type_name
            if description:
                existing.description = description
        else:
            new_setting = SystemSetting(
                key=key,
                value=value_str,
                type=type_name,
                description=description
            )
            db.add(new_setting)

        # Log change
        log = SystemSettingLog(
            admin_id=admin_id,
            key=key,
            old_value=old_value,
            new_value=value_str
        )
        db.add(log)
        
        await db.commit()
        
        obj_to_return = existing or new_setting
        await db.refresh(obj_to_return)
        
        # Update cache
        cls._cache[key] = cls._cast_value(value_str, type_name)
        
        return obj_to_return

    @classmethod
    async def bulk_update(cls, db: AsyncSession, settings: Dict[str, Any], admin_id: Optional[str] = None):
        for key, value in settings.items():
            await cls.set_setting(db, key, value, admin_id)

    @classmethod
    async def get_all_settings(cls, db: AsyncSession) -> List[SystemSetting]:
        result = await db.execute(select(SystemSetting))
        return result.scalars().all()

    @classmethod
    async def get_logs(cls, db: AsyncSession, limit: int = 100, offset: int = 0) -> List[SystemSettingLog]:
        result = await db.execute(select(SystemSettingLog).order_by(SystemSettingLog.created_at.desc()).limit(limit).offset(offset))
        return result.scalars().all()
