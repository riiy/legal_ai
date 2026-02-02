# Implementation Plan: Replace Frontend Mock Data with Backend API Data

This plan outlines the steps to replace frontend mock data with real data from the backend APIs, implementing skeleton loaders and inline error handling as specified.

## Phase 1: Foundation & API Client Setup [checkpoint: c21b55a]
- [x] Task: Audit and Define API Interfaces. Examine backend Pydantic models (in `backend/app/schemas.py`, `backend/app/point_schemas.py`) and create corresponding TypeScript interfaces in the frontend. [26c3ff8]
- [x] Task: Create/Update API Client Modules. Ensure frontend services (e.g., in `src/hooks/`) are configured to use real backend endpoints instead of returning mock promises. [153db78]
- [x] Task: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md) [c21b55a]

## Phase 2: User Dashboard & Profile Integration [checkpoint: 07a4373]
- [x] Task: Write Tests for User Dashboard Data Fetching. Create tests in `src/components/__tests__/` that mock API failure and success states for the User Dashboard. [89a37cd]
- [x] Task: Implement User Dashboard Data Integration. Replace mock data in `src/components/UserProfile.tsx` and related dashboard components. [0498de3]
- [x] Task: Implement Skeleton Loaders for User Dashboard. Add visual feedback while data is loading. [9af755e]
- [x] Task: Write Tests for Points Display. Ensure `src/components/PointsDisplay.tsx` correctly handles live data and errors. [78072d6]
- [x] Task: Implement Points Display Integration. Connect `src/hooks/usePoints.ts` to real backend endpoints. [153db78]
- [x] Task: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md) [07a4373]

## Phase 3: Lawyer Dashboard & Case Management Integration [checkpoint: f379c86]
- [x] Task: Write Tests for Lawyer Dashboard. Mock backend responses for case leads and lawyer stats. [9a03b07]
- [x] Task: Implement Lawyer Dashboard Integration. Replace mock data in `src/components/LawyerDashboard.tsx`. [f4abdbc]
- [x] Task: Write Tests for Case Analysis & Evidence. Ensure the flow from `CaseAnalysis.tsx` to `EvidenceSubmission.tsx` handles real API interactions. [f379c86]
- [x] Task: Implement Case & Evidence Integration. Update `src/hooks/useCases.tsx` and related components to use real backend storage and retrieval. [f379c86]
- [x] Task: Implement Skeleton Loaders & Error Handling for Lawyer/Case Components. [f379c86]
- [x] Task: Conductor - User Manual Verification 'Phase 3' (Protocol in workflow.md) [f379c86]

## Phase 4: Admin Dashboard & Final Cleanup [checkpoint: 11b5fd5]
- [x] Task: Write Tests for Admin Dashboard. Mock system-wide stats and management data. [c9eb2b7]
- [x] Task: Implement Admin Dashboard Integration. Replace mock data in `src/components/AdminDashboard.tsx`. [c9eb2b7]
- [x] Task: Final Mock Data Audit. Search codebase for remaining hardcoded mock objects and ensure all are replaced or removed. [b261349]
- [x] Task: Conductor - User Manual Verification 'Phase 4' (Protocol in workflow.md) [11b5fd5]
