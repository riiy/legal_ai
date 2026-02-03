# Track Specification: Lawyer Direct Leads (Case Source)

## Overview
This track implements a direct "Lead" system for lawyers. When a user chooses to contact a specific lawyer from the recommendation list, that lawyer will receive a direct lead. Unlike public marketplace cases, these direct leads can be viewed by the lawyer without consuming points (via a "Free Unlock" mechanism). This incentivizes lawyers to respond to direct inquiries.

## Functional Requirements
1.  **Lead Tracking (Backend):**
    -   Create a `LawyerLead` model to track when a user contacts a lawyer for a specific case.
    -   Fields: `id`, `case_id`, `lawyer_id`, `user_id`, `contact_time`, `status` (new, viewed, contact_unlocked, etc.).

2.  **API Endpoints (Backend):**
    -   `POST /api/lawyer/leads/create`: Called when a user clicks "Contact Lawyer".
    -   `GET /api/lawyer/leads`: Returns a list of direct leads for the logged-in lawyer.
    -   `POST /api/lawyer/leads/{lead_id}/unlock`: Performs a "Free Unlock" (0 points) to grant access to case details and contact info.
    -   Update `get_case_detail` logic to allow free access if a valid `LawyerLead` exists.

3.  **Audit Trail:**
    -   Even though the unlock is free, a `PointTransaction` record with `amount=0` must be created when the lawyer unlocks a lead.

4.  **UI Implementation (Frontend):**
    -   **Lawyer Dashboard:** Add a new sub-tab or distinct section in the "Overview" tab named "Direct Leads" (or "My Leads").
    -   **Lead Card:** Display case summary, contact time, and status.
    -   **Action:** Provide a "Free Unlock" button for direct leads instead of the standard point-based unlock.

## Acceptance Criteria
-   A user clicking "Contact Lawyer" creates a record in the database.
-   The targeted lawyer sees this case in their "Direct Leads" list.
-   The lawyer can unlock and view full details (including contact info) without point deduction.
-   A zero-point transaction is recorded in the lawyer's point history for audit purposes.
-   Standard marketplace cases still require points for unlocking.

## Out of Scope
-   Automated email notifications to lawyers (handled by a separate track/service).
-   Messaging system between users and lawyers (this track only enables contact info sharing).
