# Implementation Plan: SMTP Mail Service

Implement an asynchronous SMTP mail service using `aiosmtplib` with retry logic and pydantic-based configuration, including database persistence for auditing.

## Phase 1: Schema and Configuration [checkpoint: 5fa82c2]
- [x] Task: Update `backend/app/models.py` with `EmailLog` model 5fa82c2
- [x] Task: Create and run Alembic migration for `email_logs` table 5fa82c2
- [x] Task: Update `backend/app/config.py` and `.env.example` with SMTP settings 5fa82c2
- [x] Task: Install `aiosmtplib` dependency using `uv add aiosmtplib` 5fa82c2
- [x] Task: Conductor - User Manual Verification 'Phase 1: Setup' (Protocol in workflow.md) 5fa82c2

## Phase 2: Core Service and Persistence Logic [checkpoint: f3f117c]
- [x] Task: Write unit tests for the new email service in `backend/tests/test_email_service_v2.py` (Mocking SMTP) f3f117c
- [x] Task: Implement `EmailLog` creation and status update logic in `backend/app/services/email_service.py` f3f117c
- [x] Task: Implement `send_email` helper with `aiosmtplib` and 3-attempt retry logic f3f117c
- [x] Task: Update `send_verification_email` to use the new persistent service f3f117c
- [x] Task: Conductor - User Manual Verification 'Phase 2: Implementation' (Protocol in workflow.md) f3f117c

## Phase 3: Final Integration and Cleanup [checkpoint: 9ae0b5e]
- [x] Task: Verify existing authentication flows (user/lawyer verification) with the new service 9ae0b5e
- [x] Task: Remove legacy placeholder comments and clean up `backend/app/services/email_service.py` 9ae0b5e
- [x] Task: Run full test suite for auth and email verification 9ae0b5e
- [x] Task: Conductor - User Manual Verification 'Phase 3: Integration' (Protocol in workflow.md) 9ae0b5e
