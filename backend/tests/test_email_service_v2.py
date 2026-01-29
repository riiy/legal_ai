
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.email_service import send_email, send_verification_email
from app.models import EmailLog
from sqlalchemy import select

@pytest.mark.asyncio
async def test_send_email_success(session):
    # Mock aiosmtplib.send
    with patch("aiosmtplib.send", new_callable=AsyncMock) as mock_send:
        # Mock settings
        with patch("app.services.email_service.settings") as mock_settings:
            mock_settings.SMTP_HOST = "smtp.example.com"
            mock_settings.SMTP_PORT = 587
            mock_settings.SMTP_USER = "user"
            mock_settings.SMTP_PASSWORD = "password"
            mock_settings.SMTP_FROM_EMAIL = "from@example.com"
            mock_settings.SMTP_TLS = True

            result = await send_email(
                db=session,
                recipient="to@example.com",
                subject="Test Subject",
                body="Test Body",
                body_type="text"
            )

            assert result is True
            mock_send.assert_called_once()
            
            # Verify EmailLog persistence
            stmt = select(EmailLog).where(EmailLog.recipient == "to@example.com")
            result = await session.execute(stmt)
            log = result.scalar_one()
            assert log.status == "SENT"
            assert log.attempts == 1

@pytest.mark.asyncio
async def test_send_email_retry_success(session):
    # Mock aiosmtplib.send to fail twice then succeed
    with patch("aiosmtplib.send", side_effect=[Exception("Fail"), Exception("Fail"), AsyncMock()]):
        with patch("app.services.email_service.settings") as mock_settings:
            mock_settings.SMTP_HOST = "smtp.example.com"
            mock_settings.SMTP_PORT = 587
            mock_settings.SMTP_USER = "user"
            mock_settings.SMTP_PASSWORD = "password"
            mock_settings.SMTP_FROM_EMAIL = "from@example.com"
            mock_settings.SMTP_TLS = True

            # Reduce retry delay for testing
            with patch("asyncio.sleep", AsyncMock()):
                result = await send_email(
                    db=session,
                    recipient="retry@example.com",
                    subject="Retry Test",
                    body="Retry Body"
                )

                assert result is True
                
                # Verify EmailLog persistence
                stmt = select(EmailLog).where(EmailLog.recipient == "retry@example.com")
                result = await session.execute(stmt)
                log = result.scalar_one()
                assert log.status == "SENT"
                assert log.attempts == 3

@pytest.mark.asyncio
async def test_send_email_all_fails(session):
    # Mock aiosmtplib.send to always fail
    with patch("aiosmtplib.send", side_effect=Exception("Permanent Fail")):
        with patch("app.services.email_service.settings") as mock_settings:
            mock_settings.SMTP_HOST = "smtp.example.com"
            # ... other settings

            with patch("asyncio.sleep", AsyncMock()):
                result = await send_email(
                    db=session,
                    recipient="fail@example.com",
                    subject="Fail Test",
                    body="Fail Body"
                )

                assert result is False
                
                # Verify EmailLog persistence
                stmt = select(EmailLog).where(EmailLog.recipient == "fail@example.com")
                result = await session.execute(stmt)
                log = result.scalar_one()
                assert log.status == "FAILED"
                assert log.attempts == 3
                assert "Permanent Fail" in log.error_message
