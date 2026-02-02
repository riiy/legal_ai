# Specification: Refactor Lawyer Recommendation Logic

## Overview
Refactor the current simplistic in-memory lawyer recommendation logic into a robust, database-level weighted scoring system. This enhancement aims to improve matching accuracy and provide users with the most relevant legal professionals based on their specific case needs.

## Functional Requirements
1.  **Weighted Scoring System:** Implement a scoring algorithm that calculates a "relevance score" for each lawyer based on:
    *   **Expertise Match (Highest Weight):** Matching the case's legal field with the lawyer's specialties/tags.
    *   **Verification Status (High Weight):** Boosting lawyers who have completed professional verification.
    *   **Professional Stats (Medium Weight):** Ranking based on rating, win rate, and case count.
    *   **Location (Medium Weight):** Prioritizing lawyers in the same city/region as the case.
    *   **Activity (Low Weight):** Slight boost for lawyers with recent platform activity.
2.  **Database-Level Querying:**
    *   Replace in-memory filtering with optimized SQLAlchemy/SQL queries.
    *   Utilize JSONB containment operators (if applicable) for matching `specialties` and `tags`.
3.  **API Enhancement:**
    *   Update `POST /api/lawyer/recommend` to accept optional `location` and `user_id` context.
    *   Ensure the response includes the top 5-10 most relevant matches.
4.  **Extensibility:** Design the scoring logic to be easily tunable (e.g., via constants or system settings) as the platform scales.

## Non-Functional Requirements
*   **Performance:** Recommendation queries should execute in under 200ms for a typical dataset.
*   **Reliability:** The system must always return a set of "top-rated" lawyers if no specific matches are found, avoiding empty results.

## Acceptance Criteria
*   The recommendation API returns results sorted by the new weighted relevance score.
*   A verified lawyer with a matching specialty ranks higher than an unverified one with the same specialty.
*   Matches in the same location appear higher than distant matches, all else being equal.
*   Unit tests verify that each scoring factor correctly impacts the final ranking.

## Out of Scope
*   Real-time distance calculation (e.g., GPS-based proximity).
*   Dynamic adjustment of weights by end-users (admin-only or code-based tuning).
