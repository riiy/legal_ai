# Specification: Refine Point System Robustness

## 1. Overview
The current point system in `PointService` lacks robust handling for high-concurrency scenarios and comprehensive auditability. This track aims to harden the system by introducing operation IDs for idempotency, balance snapshots in transaction records, and stricter transaction isolation levels.

## 2. Goals
- **Idempotency:** Ensure that the same point operation (add/consume) cannot be accidentally executed multiple times due to network retries.
- **Auditability:** Every transaction must record the `balance_before` and `balance_after` to allow for chain-of-custody verification.
- **Race Condition Safety:** Prevent "double spending" or lost updates during concurrent point operations.

## 3. Technical Requirements

### 3.1 Database Schema Changes
- **`point_transactions` table:**
    - Add `operation_id` (UUID, unique index) to track unique requests.
    - Ensure `balance_before` is mandatory (currently nullable).

### 3.2 Service Logic Enhancements (`PointService`)
- **Atomic Operations:**
    - Use `SELECT ... FOR UPDATE` when fetching user accounts to lock the row during transaction processing.
- **Idempotency Check:**
    - Before processing, check if an `operation_id` already exists in `point_transactions`. If so, return the existing transaction without side effects.
- **Balance Snapshots:**
    - Explicitly calculate and store `balance_before` and `balance_after` within the locked transaction.

### 3.3 API Updates
- Update `add_points` and `consume_points` internal methods to accept an optional `operation_id`.

## 4. Acceptance Criteria
- [ ] Concurrent requests to add/consume points are processed serially per user (no race conditions).
- [ ] Retrying the same request with the same `operation_id` yields the same result without changing the balance twice.
- [ ] All new transactions have accurate `balance_before` and `balance_after` values.
- [ ] System handles negative balance prevention correctly under load.
