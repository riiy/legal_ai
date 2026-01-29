import logging
import asyncio
import aiosmtplib
from email.message import EmailMessage
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.models import EmailLog

logger = logging.getLogger(__name__)

async def send_email(
    db: AsyncSession,
    recipient: str,
    subject: str,
    body: str,
    body_type: str = "text",
    max_retries: int = 3
) -> bool:
    """
    Sends an email using SMTP and persists the transaction to the database.
    """
    # Create EmailLog entry
    email_log = EmailLog(
        recipient=recipient,
        subject=subject,
        body_type=body_type,
        status="RETRYING",
        attempts=0
    )
    db.add(email_log)
    await db.commit()
    await db.refresh(email_log)

    message = EmailMessage()
    message["From"] = settings.SMTP_FROM_EMAIL
    message["To"] = recipient
    message["Subject"] = subject
    
    if body_type == "html":
        message.set_content(body, subtype="html")
    else:
        message.set_content(body)

    success = False
    last_error = ""

    for attempt in range(1, max_retries + 1):
        email_log.attempts = attempt
        try:
            await aiosmtplib.send(
                message,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USER,
                password=settings.SMTP_PASSWORD,
                use_tls=settings.SMTP_TLS,
            )
            success = True
            email_log.status = "SENT"
            email_log.error_message = None
            break
        except Exception as e:
            last_error = str(e)
            logger.error(f"Attempt {attempt} failed to send email to {recipient}: {e}")
            email_log.error_message = last_error
            if attempt < max_retries:
                await asyncio.sleep(1)  # Wait before retry
            else:
                email_log.status = "FAILED"

    await db.commit()
    return success

async def send_verification_email(email: str, code: str, db: AsyncSession = None):
    """
    Convenience function for sending verification emails.
    If db is provided, it will use the persistent send_email logic.
    Otherwise, it falls back to logging (backward compatibility or when db is not available).
    """
    subject = "Verification Code"
    body = f"Your verification code is: {code}"
    
    if db:
        return await send_email(db, email, subject, body)
    else:
        # Fallback to logging if no DB session is provided (e.g., legacy tests)
        logger.info(f"Sending verification code {code} to {email} (LOG ONLY)")
        return True