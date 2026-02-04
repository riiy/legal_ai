import asyncio
import logging
from app.database import SessionLocal
from app.services.settings_service import SettingsService, DEFAULT_SETTINGS
from app.models import SystemSetting

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def seed_settings():
    async with SessionLocal() as db:
        logger.info("Seeding system settings...")
        
        # Descriptions
        descriptions = {
            "user_registration_points": "Points awarded to new users upon registration",
            "lawyer_registration_points": "Points awarded to new lawyers upon registration",
            "user_invite_points": "Points awarded to a user for inviting a new user",
            "lawyer_invite_points": "Points awarded for inviting a new lawyer",
            "daily_checkin_points": "Points awarded for daily check-in",
            "case_comment_points": "Points awarded to lawyers for first comment on a case",
            "lawyer_recharge_rate": "Points per 1 RMB recharge",
            "token_cost_ratio": "Tokens per 1 Point",
            "case_unlock_ratio": "Ratio of case total points required to unlock details (0.0 - 1.0)",
            "contact_unlock_ratio": "Ratio of case total points required to unlock contact (0.0 - 1.0)"
        }

        for key, value in DEFAULT_SETTINGS.items():
            await SettingsService.set_setting(
                db, 
                key, 
                value, 
                admin_id="system_seed", 
                description=descriptions.get(key)
            )
            logger.info(f"Seeded {key} = {value}")
        
        logger.info("System settings seeding complete.")

if __name__ == "__main__":
    asyncio.run(seed_settings())
