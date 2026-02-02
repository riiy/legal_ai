# Specification: Case List Enhancement (Summary, Legal Field, and Points)

## Overview
Enhance the user's case list UI to provide more immediate value by displaying a summary of the AI analysis, replacing the generic case type with the specific legal field identified by the AI, and showing the total points consumed by each case.

## Functional Requirements
1.  **UI Updates (Case List):**
    *   **Summary Snippet:** Display a truncated version (e.g., max 2 lines) of the `analysis.summary` for each case.
    *   **Legal Field Badge:** Replace the current `caseType` display with the `legal_field` value extracted from `analysis.legal_field`.
    *   **Points Cost Badge:** Display the `total_points_cost` for each case (e.g., "消耗 50 积分").
2.  **Data Handling:**
    *   **Refactor caseType:** The frontend should now prioritize `analysis.legal_field`. If `analysis` or `legal_field` is missing (for older cases), fallback to a placeholder like "待分析" or the existing legacy `caseType` if applicable.
    *   **Points Sourcing:** Use the `total_points_cost` field already present on the `Case` model.
3.  **Backend API:**
    *   Ensure the `GET /api/cases` endpoint returns the necessary fields (`analysis`, `total_points_cost`) in its response schema.

## Non-Functional Requirements
*   **Performance:** Truncation of the summary should happen efficiently on the frontend.
*   **Consistency:** The style of the new badges should match the existing Shadcn/UI theme.

## Acceptance Criteria
*   Users can see a brief summary of their case in the list view.
*   The "Case Type" badge now shows specific legal fields (e.g., "婚姻继承") instead of generic labels.
*   The total points spent on each case is clearly visible.
*   The layout remains clean and responsive on both desktop and mobile.

## Out of Scope
*   Redesigning the case details page.
*   Adding filtering or sorting by legal field (this will be a separate track).
