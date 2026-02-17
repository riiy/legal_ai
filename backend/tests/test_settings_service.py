import pytest
from sqlalchemy import select

from app.models import SystemSetting, SystemSettingLog
from app.services.settings_service import DEFAULT_SETTINGS, SettingsService


@pytest.mark.asyncio
async def test_settings_service_flow(session):
    # Clear cache to ensure isolation
    SettingsService._cache = {}
    SettingsService._cache_initialized = False

    # 1. Test Fallback

    val = await SettingsService.get_setting("user_registration_points", db=session)

    assert val == DEFAULT_SETTINGS["user_registration_points"]

    # 2. Test Set Setting

    key = "test_setting"

    value = 999

    await SettingsService.set_setting(session, key, value, admin_id="admin_1")

    # Verify DB

    stmt = select(SystemSetting).where(SystemSetting.key == key)

    result = await session.execute(stmt)

    setting = result.scalar_one()

    assert setting.value == "999"

    assert setting.type == "int"

    # Verify Cache (get_setting should return new value)

    val = await SettingsService.get_setting(key, db=session)

    assert val == 999

    # 3. Test Log

    stmt_log = select(SystemSettingLog).where(SystemSettingLog.key == key)

    result = await session.execute(stmt_log)

    log = result.scalar_one()

    assert log.new_value == "999"

    assert log.admin_id == "admin_1"

    # 4. Test Update

    await SettingsService.set_setting(session, key, 888, admin_id="admin_2")

    val = await SettingsService.get_setting(key, db=session)

    assert val == 888

    # Verify Log Count

    stmt_log_count = select(SystemSettingLog).where(SystemSettingLog.key == key)

    result = await session.execute(stmt_log_count)

    logs = result.scalars().all()

    assert len(logs) == 2

    # 5. Test Bulk Update

    updates = {"user_registration_points": 200, "new_bool_setting": True}

    await SettingsService.bulk_update(session, updates, admin_id="admin_3")

    assert await SettingsService.get_setting("user_registration_points", db=session) == 200

    assert await SettingsService.get_setting("new_bool_setting", db=session) is True
