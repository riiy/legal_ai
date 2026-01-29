# Specification: Email Verification System

## Overview
Implement a 6-digit email verification code system for both Users and Lawyers. This system ensures that all accounts are associated with a valid, accessible email address before allowing access to the platform's core features. Additionally, a human verification step (CAPTCHA) is required before sending the email, and strict IP-based rate limiting is enforced to prevent abuse.

## Functional Requirements

### 1. Data Model Changes
- Add `is_email_verified` (Boolean) and `email_verification_code` (String, nullable) fields to the `User` and `Lawyer` models.
- Add `email_verification_expires_at` (DateTime) and `last_verification_sent_at` (DateTime) fields to track code validity and resend rate limits.
- **Rate Limiting:** Implement a mechanism (e.g., Redis or database table) to track daily verification code requests per IP address.

### 2. Registration Flow
- After successful registration, the user is redirected to the login screen.
- A "Verification Required" modal appears automatically.
- **Human Verification:** The user must complete a human verification challenge (e.g., CAPTCHA) *before* the system sends the email verification code.
- Once passed, the user enters the 6-digit code sent to their registered email.

### 3. Login Flow
- If a user/lawyer attempts to log in with correct credentials but has `is_email_verified = False`:
    - The login process is halted.
    - A verification modal is displayed.
    - **Human Verification:** The user must complete a human verification challenge before a new verification code is sent.

### 4. Verification Logic
- **Code Generation:** Generate a random 6-digit numeric code.
- **Expiration:** Codes expire after 10 minutes.
- **Resend Rate Limit:** Users can request a new code every 60 seconds.
- **IP Rate Limit:** A single IP address is limited to **10 verification code requests per day**. Subsequent requests from the same IP will be blocked until the next 24-hour window.
- **Verification:** Once the correct code is entered, set `is_email_verified = True`.
- **Human Verification:** Must fail gracefully if the challenge is incorrect or missing.

### 5. Email Delivery
- Integrate an email service (or use a placeholder/logger for development) to send the verification codes.

## Non-Functional Requirements
- **Security:** Verification codes should be securely stored and cleared after use or expiration. Rate limiting and bot protection are critical.
- **Usability:** Provide clear error messages for expired/incorrect codes, failed CAPTCHA challenges, and rate limit breaches.

## Acceptance Criteria
- New users cannot access their dashboard without verifying their email.
- Existing users are prompted to verify their email on their next login attempt.
- The system prevents automated scripts from triggering email sends via the human verification step.
- The system correctly enforces the 10-minute expiration and 60-second resend limit.
- **The system blocks verification code requests from an IP address after 10 attempts in a single day.**
- Both users and lawyers use the same verification logic.

## Out of Scope
- Phone number verification.
- Change of email address during the verification process (must be handled via profile settings after verification).
- Professional verification for lawyers (this is a separate existing process).
