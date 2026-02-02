# Plan: Update Lawyer Expertise Areas to Match Case Tags

## Phase 1: Backend API Implementation [checkpoint: 923f92f]
- [x] Task: Create a utility service `backend/app/services/case_tags_service.py` to parse `cases_tags.md` into a hierarchical JSON structure. [c8c57c1]
- [x] Task: Write tests for the parser service (mocking the file read). [c8c57c1]
- [x] Task: Implement `GET /api/meta/case-tags` endpoint in `backend/app/api/meta.py` to serve the parsed tags. [85604a2]
- [x] Task: Write tests for the API endpoint. [85604a2]
- [x] Task: Conductor - User Manual Verification 'Backend API Implementation' (Protocol in workflow.md) [923f92f]

## Phase 2: Frontend Integration [checkpoint: 3810596]
- [x] Task: Create a reusable `CaseTagSelect` component (using Shadcn/UI Multi-select or Command) that fetches data from `/api/meta/case-tags`. [38676a7]
- [x] Task: Update the Lawyer Profile Settings page (`src/components/LawyerAuthPage.tsx` or `LawyerDashboard.tsx` where settings are) to use `CaseTagSelect` for the `specialties` field. [38676a7]
- [x] Task: Ensure the selected values (leaf node strings) are correctly passed to the update profile API. [38676a7]
- [x] Task: Conductor - User Manual Verification 'Frontend Integration' (Protocol in workflow.md) [6723b7b]

## Phase 3: Validation and Polish [checkpoint: 2c29b99]
- [x] Task: Verify end-to-end flow: Load settings -> Select tags -> Save -> Reload ensures persistence. [592d053]
- [x] Task: Verify that case matching/recommendation logic (if dependent on exact string matches) still works with the new tag format. [592d053]
- [x] Task: Conductor - User Manual Verification 'Validation and Polish' (Protocol in workflow.md) [592d053]
