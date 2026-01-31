# Implementation Plan - Evidence Checklist

## Phase 1: Backend & Data Model [checkpoint: b527884]
- [x] Task: Create a reproduction test case for fetching and saving the evidence checklist in `Case` model (Red Phase).
- [x] Task: Modify `Case` model to add `evidence_checklist` JSON field.
- [x] Task: Create and apply Alembic migration.
- [x] Task: Update Pydantic schemas (`CaseRead`, `CaseUpdate`) to include `evidence_checklist`.
- [x] Task: Update `CaseService` or `cases.py` API to handle the new field.
- [x] Task: Update `AIService` to generate the structured checklist during case analysis.
- [x] Task: Verify all backend tests pass (Green Phase).
- [x] Task: Conductor - User Manual Verification 'Phase 1: Backend & Data Model' (Protocol in workflow.md)

## Phase 2: Frontend - UI & Interaction
- [ ] Task: Create a basic test for the `EvidenceChecklist` component (Red Phase).
- [ ] Task: Install `dnd-kit` (or similar) for drag-and-drop functionality.
- [ ] Task: Create `EvidenceChecklist` component with "Available" and "Missing" zones.
- [ ] Task: Implement drag-and-drop logic using the installed library.
- [ ] Task: Integrate `EvidenceChecklist` into the `EvidenceSubmission` parent component.
- [ ] Task: Connect component to backend API (fetch on load, save on change).
- [ ] Task: Ensure responsive design for mobile (touch support).
- [ ] Task: Verify all frontend tests pass (Green Phase).
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Frontend - UI & Interaction' (Protocol in workflow.md)
