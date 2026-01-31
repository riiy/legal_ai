# Specification: Replace Frontend Mock Data with Backend API Data

## Overview
This track focuses on replacing static mock data across major frontend components with real data fetched from the backend APIs. This will ensure the application reflects the actual state of the database and provides a functional experience for users, lawyers, and administrators.

## Functional Requirements
- **Data Integration:** Replace hardcoded mock data with asynchronous API calls in the following areas:
    - **Dashboards:** User, Lawyer, and Admin dashboards should display real stats and lists.
    - **Case Management:** Case Analysis and Evidence Submission components must interact with backend endpoints.
    - **User Account:** User Profiles and Points Display must show live data.
- **Loading & Error States:**
    - Implement **Skeleton Loaders** for individual components to improve perceived performance while data is fetching.
    - Implement **Inline Error Messages** within components to gracefully handle API failures or empty states.
- **API Client:** Use the existing frontend API structure (assuming `axios` or `fetch` with established patterns) to communicate with the FastAPI backend.

## Non-Functional Requirements
- **Type Safety:** Ensure all API responses are properly typed using TypeScript interfaces that match the backend's Pydantic schemas.
- **Performance:** Ensure that data fetching doesn't cause unnecessary re-renders.
- **Security:** Ensure that API requests include necessary authentication headers (JWT) where required.

## Acceptance Criteria
- [ ] Dashboards (User, Lawyer, Admin) show real data from the database.
- [ ] Evidence submission and case analysis successfully send/receive data to/from the backend.
- [ ] Points and Profile information are accurate and live.
- [ ] Skeleton loaders are visible while data is being fetched.
- [ ] Inline error messages appear if an API call fails.
- [ ] No hardcoded mock data remains in the targeted components.

## Out of Scope
- Implementing new backend endpoints (assuming all are ready per Question 2).
- Designing new UI components (beyond skeletons for existing ones).
- Refactoring the entire state management system.
