# Implementation Plan: Email Verification System

## Phase 1: Backend Data Model & Infrastructure [checkpoint: 950c33c]
- [x] Task: Database Migration - Add verification fields to User and Lawyer models 5f78bcd
    - [x] Add `is_email_verified`, `email_verification_code`, `email_verification_expires_at`, `last_verification_sent_at` to `User` and `Lawyer` models in `backend/app/models.py`.
    - [x] Create and run Alembic migration: `alembic revision --autogenerate -m "add_email_verification_fields"`.
- [x] Task: Rate Limiting Infrastructure 04c006a
    - [x] Create a new model/table `IPRateLimit` to track daily requests (IP, request_count, last_request_date).
    - [x] Implement a utility/service to check and increment IP-based request counts.
- [x] Task: Email Service Integration bb82bd3
    - [x] Create a skeleton `email_service.py` in `backend/app/services/`.
    - [x] Implement a `send_verification_email` function (use logging/mock for development if SMTP is not configured).
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Backend Data Model & Infrastructure' (Protocol in workflow.md)

## Phase 2: Backend Logic & API Implementation [checkpoint: d0fc227]
- [x] Task: Write Tests for Verification Logic 5d03f69
    - [x] Create `backend/tests/test_email_verification.py`.
    - [x] Write failing tests for code generation, expiration (10 min), resend limit (60s), and IP rate limit (10/day).
- [x] Task: Implement Verification API Endpoints 560b299
    - [x] Create `POST /auth/request-verification` (triggers email send, includes CAPTCHA validation).
    - [x] Create `POST /auth/verify-code` (validates 6-digit code).
- [x] Task: Update Authentication Logic 560b299
    - [x] Modify `login` endpoint to check `is_email_verified` and return a specific error/status if False.
    - [x] Modify `register` endpoint to initialize verification state but not grant full access until verified.
- [x] Task: Implement Human Verification (CAPTCHA) Backend fa5aaa3
    - [x] Add a service to validate CAPTCHA tokens (e.g., Google reCAPTCHA or simple image-based).
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Backend Logic & API Implementation' (Protocol in workflow.md)

## Phase 3: Frontend Implementation [checkpoint: 9529dfc]
- [x] Task: Create Verification Modal Component 766d012
    - [x] Build `src/components/EmailVerificationModal.tsx` using Shadcn/UI (Dialog, InputOTP).
    - [x] Add state management for code input, timer, and error messages.
- [x] Task: Integrate CAPTCHA on Frontend 03c7d49
    - [x] Add CAPTCHA component to the verification modal.
- [x] Task: Update Auth Flow in UI 02c2102
    - [x] Update `AuthPage.tsx` and `LawyerAuthPage.tsx` to handle the "verification required" response from the backend and trigger the modal.
    - [x] Ensure existing users see the modal upon their next login if not verified.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Frontend Implementation' (Protocol in workflow.md)

## Phase 4: Final Integration & Cleanup
- [ ] Task: Full System Testing
    - [ ] Verify end-to-end flow: Register -> Verification Modal -> CAPTCHA -> Receive Email -> Verify Code -> Dashboard.
    - [ ] Verify IP rate limiting by attempting 11 requests from the same environment.
- [ ] Task: Documentation & Style Check
    - [ ] Ensure all new code follows the project's style guides.
    - [ ] Update API documentation if applicable.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Final Integration & Cleanup' (Protocol in workflow.md)
