
import pytest
from app.services.email_service import send_verification_email
import logging

@pytest.mark.asyncio
async def test_send_verification_email(caplog):
    # This is a mock test since we are logging for now
    with caplog.at_level(logging.INFO):
        await send_verification_email("test@example.com", "123456", db=None)
        
    assert "Sending verification code 123456 to test@example.com (LOG ONLY)" in caplog.text
