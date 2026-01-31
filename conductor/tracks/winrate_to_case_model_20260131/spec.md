# Specification: Store Win Rate to Case Model

## Overview
This feature involves adding a dedicated `win_rate` column to the `Case` model in the backend database. Currently, win rate predictions are part of the unstructured JSON `analysis` field. Extracting this into a structured integer column will facilitate easier data analytics, reporting, and marketplace optimization (sorting/filtering).

## Functional Requirements
1.  **Database Schema Update**: Add a `win_rate` column to the `cases` table.
    -   **Type**: Integer (representing the percentage, e.g., `85` for 85%).
    -   **Nullability**: Nullable. The field will be `null` until AI analysis is performed.
2.  **AI Service Integration**: Update the `AIService` (or the logic processing the AI analysis) to parse the predicted win rate from the AI response and populate the `win_rate` field on the `Case` record.
3.  **API Updates**:
    -   Include the `win_rate` field in the `Case` schemas for both public and internal APIs.
    -   **Visibility**: The win rate should be accessible to:
        -   **Lawyers** via the Case Marketplace.
        -   **Users** via their Case Dashboard.
        -   **Administrators** via the Admin management APIs.

## Non-Functional Requirements
-   **Data Consistency**: Ensure that the `win_rate` column is kept in sync with the value stored within the `analysis` JSON blob if both exist.
-   **Type Safety**: Use Pydantic models to ensure the win rate is validated as an integer between 0 and 100 (if applicable) during API transactions.

## Acceptance Criteria
-   [ ] A new migration file exists adding `win_rate` (Integer, Nullable) to the `cases` table.
-   [ ] When a case analysis is generated, the `win_rate` field in the database is correctly populated with the integer value from the AI prediction.
-   [ ] The Case Marketplace API returns the `win_rate` for each case.
-   [ ] The User Case Details API returns the `win_rate`.
-   [ ] The Admin Case Management API returns the `win_rate`.

## Out of Scope
-   Retroactively populating `win_rate` for existing cases (this can be handled by a separate script if needed, but is not part of the core feature implementation).
-   Implementing advanced filtering/sorting UI in the frontend (the API should support it, but UI changes are secondary).
