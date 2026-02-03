# Implementation Plan - Refine Point System Robustness

## Phase 1: Database Migration & Schema Updates [checkpoint: b3c3d89]
- [x] Task: Create Alembic migration to add `operation_id` to `point_transactions`.
    - [x] Create migration script `add_operation_id_to_point_transactions`.
    - [x] Apply migration.
- [x] Task: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md)

## Phase 2: Service Layer Hardening (TDD)
- [ ] Task: Create reproduction test case for race conditions.
    - [ ] Write a test `tests/test_points_race_condition.py` that simulates concurrent point updates.
    - [ ] Verify it fails or produces inconsistent results with current implementation.
- [ ] Task: Implement Idempotency and Locking in `PointService`.
    - [ ] Update `PointService.add_points` to accept `operation_id`.
    - [ ] Implement `SELECT FOR UPDATE` logic in `get_user_account` and `get_lawyer_account`.
    - [ ] Add check for existing `operation_id` at the start of transaction.
    - [ ] Ensure `balance_before` and `balance_after` are correctly recorded.
- [ ] Task: Fix race condition test.
    - [ ] Run `tests/test_points_race_condition.py` and ensure it passes.
- [ ] Task: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md)

## Phase 3: API Integration & Verification
- [ ] Task: Update API endpoints to support/pass `operation_id`.
    - [ ] Update `app/api/points.py` to accept `X-Operation-ID` header or request body field (optional, for clients utilizing idempotency).
    - [ ] Ensure internal calls (like check-in) generate deterministic operation IDs (e.g., `checkin_{user_id}_{date}`).
- [ ] Task: Verify Check-in Idempotency.
    - [ ] Write test to ensure calling check-in multiple times for same day/user returns success but doesn't add points multiple times.
- [ ] Task: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md)
