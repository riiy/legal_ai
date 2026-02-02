# Implementation Plan: Refactor Lawyer Recommendation Logic

## Phase 1: Database and Schema Updates [checkpoint: 7c0c60c]
- [x] Task: Review `backend/app/models.py` and `backend/app/schemas.py`. Ensure `Lawyer` model has indexed fields for `specialties` (JSONB), `location`, `verified`, `rating`, `win_rate`, and `updated_at` (for activity).
- [x] Task: Create a database migration (if needed) to add missing indexes for performance optimization.
- [x] Task: Update the `RecommendRequest` schema in `backend/app/schemas.py` (or create it) to include `location` and `case_id` (optional) for better context.
- [x] Task: Conductor - User Manual Verification 'Database and Schema Updates' (Protocol in workflow.md)

## Phase 2: Core Logic Implementation [checkpoint: b9e7b28]
- [x] Task: Create a new service method `backend/app/services/recommendation_service.py` (or extending `lawyer_service.py`) to handle the weighted scoring logic.
- [x] Task: Implement the scoring algorithm using SQLAlchemy expressions:
    -   Base score = 0.
    -   +50 points for matching `specialties` (using JSONB containment/intersection).
    -   +30 points for `verified=True`.
    -   +20 points for location match.
    -   +10 * (rating / 5) points for quality.
    -   +5 points for activity (e.g., updated in last 7 days).
- [x] Task: Update the `POST /api/lawyer/recommend` endpoint in `backend/app/api/lawyer.py` to use this new service method.
- [x] Task: Conductor - User Manual Verification 'Core Logic Implementation' (Protocol in workflow.md)

## Phase 3: Testing and Validation [checkpoint: e69505e]
- [x] Task: Write comprehensive unit tests in `backend/tests/test_recommendation_logic.py`:
    -   Test strict matching (perfect candidate).
    -   Test partial matching (location mismatch but good expertise).
    -   Test fallback (no matches, returning top rated).
- [x] Task: Verify performance with a mock dataset of lawyers.
- [x] Task: Conductor - User Manual Verification 'Testing and Validation' (Protocol in workflow.md)
