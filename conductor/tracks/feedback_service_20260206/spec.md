# Specification: User Feedback Service

## Goal
Implement a feedback service that allows users and lawyers to submit feedback about the platform. This includes defining the data schema, implementing API endpoints, persisting data to the database, and providing an admin interface for reviewing feedback.

## Core Requirements
1.  **Feedback Submission:**
    -   Users (authenticated) and Lawyers (authenticated) can submit feedback.
    -   Feedback content must include text and an optional rating (1-5 stars).
    -   System captures the submitter's ID, role, and timestamp automatically.
2.  **Data Storage:**
    -   Store feedback in a dedicated PostgreSQL table (`feedbacks`).
    -   Fields: `id`, `user_id` (nullable), `lawyer_id` (nullable), `content`, `rating`, `created_at`, `status` (e.g., 'new', 'read', 'archived').
3.  **API Endpoints:**
    -   `POST /api/feedback`: Submit new feedback.
    -   `GET /api/admin/feedback`: Retrieve feedback list (Admin only).
4.  **Admin View:**
    -   Allow admins to view feedback details.
    -   (Optional for MVP) Ability to update feedback status.
5.  **Validation & Security:**
    -   Validate input length and rating range.
    -   Ensure only authenticated users/lawyers can submit.
    -   Ensure only admins can read feedback.

## Tech Stack Alignment
-   **Backend:** Python (FastAPI), SQLAlchemy (Async), Pydantic.
-   **Database:** PostgreSQL.
-   **Frontend:** React (for integration later, though this track focuses on backend service).

## Acceptance Criteria
-   [ ] Database migration created and applied for `feedbacks` table.
-   [ ] `POST /api/feedback` successfully creates a record.
-   [ ] `GET /api/admin/feedback` returns paginated results.
-   [ ] Unit tests cover submission and retrieval logic.
-   [ ] Invalid inputs (e.g., rating > 5) return 400 errors.
