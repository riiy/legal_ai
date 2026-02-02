# Implementation Plan: Case List Enhancement (Summary, Legal Field, and Points)

## Phase 1: Backend Verification [checkpoint: b54d491]
- [x] Task: Verify that the `CaseResponse` and `CaseListResponse` schemas in `backend/app/schemas.py` include `analysis` and `total_points_cost`. [125d038]
- [x] Task: Write a unit test in `backend/tests/test_cases.py` to ensure the `GET /api/cases` endpoint returns these fields correctly. [125d038]
- [x] Task: Implement any missing schema fields in `backend/app/schemas.py`. [125d038]
- [x] Task: Conductor - User Manual Verification 'Backend Verification' (Protocol in workflow.md) [125d038]

## Phase 2: Frontend Data Models and Components [checkpoint: 1174960]
- [x] Task: Update the `CaseData` interface in `src/App.tsx` (or wherever it's centralized) to include `total_points_cost`. [1270274]
- [x] Task: Update the `UserProfile` component (or the specific case list sub-component) to handle the new fields. [1174960]
- [x] Task: Create a truncated summary component or utility function to display the first 2 lines of `analysis.summary`. [1174960]
- [x] Task: Conductor - User Manual Verification 'Frontend Data Models and Components' (Protocol in workflow.md) [1174960]

## Phase 3: UI Refinement and Fallback Logic [checkpoint: f95b271]
- [x] Task: Implement the fallback logic for `legal_field`: if `analysis.legal_field` is missing, display "待分析". [1174960]
- [x] Task: Replace the `caseType` badge with the `legal_field` badge in the UI. [1174960]
- [x] Task: Add the `total_points_cost` badge/text to the case card metadata. [1174960]
- [x] Task: Verify responsive layout on mobile screens to ensure the additional information doesn't clutter the UI. [f95b271]
- [x] Task: Conductor - User Manual Verification 'UI Refinement and Fallback Logic' (Protocol in workflow.md) [f95b271]

## Phase 4: Final Validation [checkpoint: 25ad280]
- [x] Task: Verify end-to-end: Create a case -> Analyze -> Check list view for summary, legal field, and points. [25ad280]
- [x] Task: Verify older cases (without analysis) display the correct fallback for legal field and 0 points (or their actual cost). [25ad280]
- [x] Task: Conductor - User Manual Verification 'Final Validation' (Protocol in workflow.md) [25ad280]
