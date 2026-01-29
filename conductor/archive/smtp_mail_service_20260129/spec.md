# Specification: SMTP Mail Service Implementation (with Persistence)

## Overview
Implement a robust, asynchronous mail service using the SMTP protocol and persist all email transactions to the database for auditing and troubleshooting.

## Functional Requirements
- **Asynchronous SMTP Client**: Use `aiosmtplib` for non-blocking email dispatch.
- **Configuration Management**: Integrate SMTP settings into `app/config.py`.
- **Reliability (Retry Logic)**: Implement a 3-attempt retry mechanism for transient failures.
- **Email Persistence (Auditing)**: Create an `EmailLog` database model to record every email attempt, including recipient, subject, status (SENT, FAILED, RETRYING), timestamp, and any error messages.
- **Extensible Architecture**: Support multiple email types and HTML/Text formats.

## Database Schema (EmailLog)
- `id`: Primary Key
- `recipient`: String
- `subject`: String
- `body_type`: String (html/text)
- `status`: String (SENT, FAILED, RETRYING)
- `attempts`: Integer
- `error_message`: Text (optional)
- `created_at`: DateTime

## Configuration Parameters
The following variables will be added to `.env` and `app/config.py`:
- `SMTP_HOST`: The SMTP server address.
- `SMTP_PORT`: The SMTP server port.
- `SMTP_USER`: Username for SMTP authentication.
- `SMTP_PASSWORD`: Password for SMTP authentication.
- `SMTP_FROM_EMAIL`: The email address displayed as the sender.
- `SMTP_TLS`: Boolean flag to enable/disable TLS/SSL.

## Acceptance Criteria
- [ ] `Settings` class successfully loads all SMTP configuration parameters.
- [ ] `email_service.py` is updated to use `aiosmtplib` for real email delivery.
- [ ] `EmailLog` table is correctly created and populated.
- [ ] A retry mechanism handles temporary failures correctly.
- [ ] Unit tests demonstrate successful email dispatch (mocked) and persistence logic.

## Out of Scope
- Specific HTML templates for all future email types.
- Setting up a physical SMTP server.
