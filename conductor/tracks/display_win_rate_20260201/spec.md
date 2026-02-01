# Specification: Display Case Win Rate

## Overview
The "win rate" (probability of winning) for a case is correctly calculated by the AI and stored in the `cases.win_rate` database column, but it is currently not being displayed in several key areas of the frontend application. This track aims to expose this data to both users and lawyers in their respective views.

## Functional Requirements
- Display the case win rate in the following locations:
  - **Lawyer Views**:
    - Case List (Marketplace)
    - Case Details page
    - Lawyer Dashboard ('My Cases' view)
  - **User Views**:
    - User's 'My Cases' list page
    - User's Case List view (if distinct from 'My Cases')
- The win rate should be displayed as a percentage (e.g., "85%").
- If the win rate is `null` or 0, a placeholder like "N/A" or "Calculating..." should be shown.

## Technical Details
- **Backend**: 
  - Ensure `win_rate` is included in the Pydantic schemas for case responses (`CaseSchema`, `CaseResponse`, etc.).
  - The `Case` model already has a `win_rate` column (Integer).
- **Frontend**:
  - Update API types in `src/types/api.ts` to include `win_rate`.
  - Modify UI components to render the `winRate` property from the case data.

## Acceptance Criteria
- [ ] Users can see the win rate for their own cases on their dashboard/list.
- [ ] Lawyers can see the win rate when browsing available cases in the marketplace.
- [ ] Lawyers can see the win rate in the detailed view of a case.
- [ ] Lawyers can see the win rate for cases they have accepted/are handling.
- [ ] UI handles missing win rate data gracefully.

## Out of Scope
- Re-calculating or modifying the logic for generating the win rate.
- UI/UX redesigns beyond adding the win rate display.
