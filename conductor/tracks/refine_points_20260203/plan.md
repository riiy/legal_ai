# Implementation Plan - Refine Point System Robustness

## Phase 1: Database Migration & Schema Updates [checkpoint: b3c3d89]
- [x] Task: Create Alembic migration to add `operation_id` to `point_transactions`.
    - [x] Create migration script `add_operation_id_to_point_transactions`.
    - [x] Apply migration.
- [x] Task: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md)

## Phase 2: Service Layer Hardening (TDD) [checkpoint: 271dff8]
- [x] Task: Create reproduction test case for race conditions.
    - [x] Write a test `tests/test_points_race_condition.py` that simulates concurrent point updates.
    - [x] Verify it fails or produces inconsistent results with current implementation.
- [x] Task: Implement Idempotency and Locking in `PointService`.
    - [x] Update `PointService.add_points` to accept `operation_id`.
    - [x] Implement `SELECT FOR UPDATE` logic in `get_user_account` and `get_lawyer_account`.
    - [x] Add check for existing `operation_id` at the start of transaction.
    - [x] Ensure `balance_before` and `balance_after` are correctly recorded.
- [x] Task: Fix race condition test.
    - [x] Run `tests/test_points_race_condition.py` and ensure it passes.
- [x] Task: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md)

## Phase 3: API Integration & Verification [checkpoint: e8b95b8]
- [x] Task: Update API endpoints to support/pass `operation_id`.
    - [x] Update `app/api/points.py` to accept `X-Operation-ID` header or request body field (optional, for clients utilizing idempotency).
    - [x] Ensure internal calls (like check-in) generate deterministic operation IDs (e.g., `checkin_{user_id}_{date}`).
- [x] Task: Verify Check-in Idempotency.
    - [x] Write test to ensure calling check-in multiple times for same day/user returns success but doesn't add points multiple times.
- [x] Task: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md)
