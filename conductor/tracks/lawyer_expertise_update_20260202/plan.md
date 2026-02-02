# Plan: Update Lawyer Expertise Areas to Match Case Tags

## Phase 1: Backend API Implementation
- [x] Task: Create a utility service `backend/app/services/case_tags_service.py` to parse `cases_tags.md` into a hierarchical JSON structure. [c8c57c1]
- [x] Task: Write tests for the parser service (mocking the file read). [c8c57c1]
- [ ] Task: Implement `GET /api/settings/case-tags` endpoint in `backend/app/api/settings.py` (or create new `backend/app/api/meta.py` if appropriate) to serve the parsed tags.
- [ ] Task: Write tests for the API endpoint.
- [ ] Task: Conductor - User Manual Verification 'Backend API Implementation' (Protocol in workflow.md)

## Phase 2: Frontend Integration
- [ ] Task: Create a reusable `CaseTagSelect` component (using Shadcn/UI Multi-select or Command) that fetches data from `/api/settings/case-tags`.
- [ ] Task: Update the Lawyer Profile Settings page (`src/components/LawyerAuthPage.tsx` or `LawyerDashboard.tsx` where settings are) to use `CaseTagSelect` for the `specialties` field.
- [ ] Task: Ensure the selected values (leaf node strings) are correctly passed to the update profile API.
- [ ] Task: Conductor - User Manual Verification 'Frontend Integration' (Protocol in workflow.md)

## Phase 3: Validation and Polish
- [ ] Task: Verify end-to-end flow: Load settings -> Select tags -> Save -> Reload ensures persistence.
- [ ] Task: Verify that case matching/recommendation logic (if dependent on exact string matches) still works with the new tag format.
- [ ] Task: Conductor - User Manual Verification 'Validation and Polish' (Protocol in workflow.md)
