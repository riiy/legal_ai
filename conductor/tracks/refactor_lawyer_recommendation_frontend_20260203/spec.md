# Track Specification: Refactor Lawyer Recommendation Frontend

## Overview
This track focuses on refactoring the `LawyerRecommendation` frontend component to correctly integrate with the existing backend API endpoint `/api/lawyer/recommend`. The current frontend implementation uses an incorrect parameter name (`specialty`) and simple keyword matching. The new implementation will align with the backend's `RecommendRequest` schema, prioritizing AI-analyzed case data.

## Functional Requirements
1.  **Update API Request Payload:**
    -   Change the request body to match the `RecommendRequest` schema:
        -   `legal_field`: Primary field.
        -   `location`: Optional (can be inferred or omitted for now).
        -   `case_id`: Optional context.
        -   `limit`: Number of recommendations.
    -   **Logic for `legal_field`:**
        -   Primary: Use `caseData.analysis.legalField` if available.
        -   Fallback: Use the existing client-side keyword matching logic (analyzing conversation text) if the AI analysis is missing.
    -   **Logic for `case_id`:** Pass `caseData.id` if available.

2.  **Update Lawyer Card UI:**
    -   Bind UI elements to the actual data returned in `LawyerResponse`.
    -   **Verification Badge:** Display a "Verified" badge/icon if `lawyer.verified` (or `lawyer.is_email_verified`) is true.
    -   **Stats:** Display actual `rating`, `case_count`, and `win_rate` from the API response.
    -   **Tags:** Display `specialties` or `tags` returned by the backend.
    -   **Removal:** Remove the hardcoded "Recommended" badge logic that checks for `lawyer.id === '1'`.

3.  **Error Handling:**
    -   Gracefully handle cases where no lawyers are returned (empty state).
    -   Maintain existing loading states.

## Non-Functional Requirements
-   **Type Safety:** Ensure strict TypeScript typing using the backend-aligned interfaces.
-   **Performance:** Avoid unnecessary re-renders or API calls.

## Acceptance Criteria
-   The frontend successfully calls `POST /api/lawyer/recommend` with the correct `legal_field` derived from the case context.
-   The request payload includes `case_id` when available.
-   The Lawyer Cards display real data from the backend (no hardcoded "Recommended" badges).
-   The "Verified" status is correctly displayed based on backend data.
-   TypeScript interfaces for `Lawyer` and `RecommendRequest` match the backend schemas.

## Out of Scope
-   Changes to the Backend API (this is a frontend-only refactor).
-   Implementation of location-based filtering (unless data is readily available).
