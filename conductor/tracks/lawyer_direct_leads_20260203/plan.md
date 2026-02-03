# Implementation Plan - Lawyer Direct Leads (Case Source)

## Phase 1: Backend Model and Service Implementation [checkpoint: cf20cfb]
This phase establishes the data model and core business logic for handling direct leads.

- [x] Task: Create `LawyerLead` Model f3a9e9a
    - [ ] Define the model in `backend/app/models.py`.
    - [ ] Generate database migration using Alembic.
    - [ ] Apply migration to update the database schema.

- [x] Task: Implement Lead Service Logic 58e683e
    - [ ] Create `backend/app/services/lead_service.py`.
    - [ ] Implement `create_lead` method.
    - [ ] Implement `get_lawyer_leads` method.
    - [ ] Implement `process_free_unlock` method (integrating with `point_service` for 0-point transaction).

- [x] Task: Create/Update API Endpoints 6cb09dc
    - [ ] Create `backend/app/api/leads.py`.
    - [ ] Implement `POST /create` (User action).
    - [ ] Implement `GET /` (Lawyer action).
    - [ ] Implement `POST /{lead_id}/unlock` (Lawyer action).
    - [ ] Register new router in `main.py`.

- [x] Task: Write Backend Tests (TDD) 87de7dd
    - [ ] Test lead creation.
    - [ ] Test lead retrieval.
    - [ ] Test 0-point unlock logic and transaction recording.

- [ ] Task: Conductor - User Manual Verification 'Backend Model and Service Implementation' (Protocol in workflow.md)

## Phase 2: Frontend Integration [checkpoint: fca4ee2]
This phase updates the Lawyer Dashboard to display and interact with direct leads.

- [x] Task: Update Frontend Types and API Client e2d7a92
    - [ ] Define `LawyerLead` interface in `src/types/index.ts` (or relevant file).
    - [ ] Add API calls to `src/services/api.ts` (or `useLawyerCases` hook).

- [x] Task: Implement "Contact Lawyer" Action (User Side) 3dc8340
    - [ ] Update `LawyerRecommendation` component to call the `create_lead` API when "Contact" is clicked.

- [x] Task: Update Lawyer Dashboard (Lawyer Side) 8279315
    - [ ] Add "Direct Leads" section to `LawyerDashboard.tsx`.
    - [ ] Implement list view for leads.
    - [ ] Implement "Free Unlock" button and integration.

- [ ] Task: Conductor - User Manual Verification 'Frontend Integration' (Protocol in workflow.md)
