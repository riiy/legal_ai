# Implementation Plan - Refactor Lawyer Recommendation Frontend

## Phase 1: Refactor Recommendation Logic and UI [checkpoint: a7863ea]
This phase focuses on updating the `LawyerRecommendation` component to correctly interface with the backend API and display data-driven results.

- [x] Task: Define TypeScript Interfaces
    - [ ] Define `RecommendRequest` interface matching the backend schema.
    - [ ] Update `Lawyer` interface to match `LawyerResponse` (add `verified`, `isEmailVerified`, `caseCount`, etc.).
    - [ ] Create mock data for tests based on these new interfaces.

- [x] Task: Refactor API Integration (TDD)
    - [ ] Create/Update `src/components/__tests__/LawyerRecommendation.test.tsx`.
    - [ ] Write a failing test that verifies the API is called with the correct payload (`legal_field`, `case_id`) when `caseData` is provided.
    - [ ] Implement the payload construction logic (prioritizing AI analysis with keyword fallback).
    - [ ] Update the `fetch` call to use the new payload and endpoint.
    - [ ] Verify the test passes.

- [x] Task: Refactor Lawyer Card UI (TDD)
    - [ ] Write a failing test to verify that "Verified" badges and stats (`rating`, `case_count`) are rendered based on mock data.
    - [ ] Write a failing test to ensure the hardcoded "Recommended" badge (id==='1') is NOT present.
    - [ ] Update the JSX to render the "Verified" badge based on `verified` or `isEmailVerified`.
    - [ ] Bind `rating`, `cases` (case_count), and `winRate` to the actual data fields.
    - [ ] Remove the hardcoded recommendation logic.
    - [ ] Verify all tests pass.

- [x] Task: Conductor - User Manual Verification 'Refactor Lawyer Recommendation Frontend' (Protocol in workflow.md)
