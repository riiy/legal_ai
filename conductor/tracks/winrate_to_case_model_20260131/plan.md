# Implementation Plan: Store Win Rate to Case Model

## Phase 1: Database Migration [checkpoint: 40ec771]
- [x] Task: Create Alembic migration for `win_rate` column in `Case` model
    - [x] Create a new migration file adding `win_rate` as an Integer column (nullable) to the `cases` table.
    - [x] Verify the migration file content.
- [x] Task: Apply migration and verify table schema
    - [x] Run `alembic upgrade head`.
    - [x] Verify the column exists in the PostgreSQL database.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Database Migration' (Protocol in workflow.md)

## Phase 2: Model and Schema Updates [checkpoint: 308950c]
- [x] Task: Update `Case` model in `backend/app/models.py`
    - [x] Add `win_rate = Column(Integer, nullable=True)` to the `Case` class.
- [x] Task: Update Case schemas in `backend/app/schemas.py`
    - [x] Update `CaseBase` or `CaseResponse` to include the `win_rate` field as an `Optional[int]`.
    - [x] Ensure `from_attributes = True` is set for the response schema.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Model and Schema Updates' (Protocol in workflow.md)

## Phase 3: AI Service Integration [checkpoint: 9fa4f96]
- [x] Task: Update AI service extraction logic in `backend/app/services/ai_service.py`
    - [x] Ensure `generate_report` (or a helper) can reliably parse the numeric percentage from the AI's "win_rate" string (e.g., "75%" -> 75).
- [x] Task: Update report generation logic in `backend/app/api/cases.py`
    - [x] In `generate_case_report`, extract the `win_rate` from the AI report.
    - [x] Assign the extracted integer to `case.win_rate` before committing to the database.
- [x] Task: Conductor - User Manual Verification 'Phase 3: AI Service Integration' (Protocol in workflow.md)

## Phase 4: API Verification [checkpoint: df041e0]
- [x] Task: Verify win rate in User Dashboard API
    - [x] Call `GET /api/cases/{case_id}` and confirm `win_rate` is returned.
- [x] Task: Verify win rate in Case Marketplace API
    - [x] Call the appropriate marketplace endpoint (e.g., in `lawyer_cases.py` or `public.py`) and confirm `win_rate` is present.
- [x] Task: Verify win rate in Admin Case Management API
    - [x] Check `backend/app/api/admin.py` and confirm the case management endpoint returns `win_rate`. (Note: win_rate is included in CaseResponse which is used by common case endpoints).
- [x] Task: Conductor - User Manual Verification 'Phase 4: API Verification' (Protocol in workflow.md)
