# Implementation Plan: Display Case Win Rate

Fix the bug where the calculated win rate for a case is not displayed in various frontend views for both users and lawyers.

## Phase 1: Frontend UI Updates (Display Fixes)

- [x] Task: Fix win rate display in Lawyer Dashboard (Case List) a75e820
    - [ ] Update `src/components/LawyerDashboard.tsx` to display `win_rate` even when it is 0 (use `c.win_rate !== null` instead of just `c.win_rate`).
- [x] Task: Fix win rate display in User Profile (My Cases) 320a181
    - [ ] Update `src/components/UserProfile.tsx` to handle `win_rate` correctly. Check both `caseItem.win_rate` and `caseItem.analysis.winRate`. Ensure it displays when the value is 0.
- [x] Task: Implement Case Detail View for Lawyers 60e259f
    - [ ] In `src/components/LawyerDashboard.tsx`, implement the `selectedCaseId` logic to show a detail view when "查看详情" is clicked.
    - [ ] Use `getCaseDetail` from `useLawyerCases` hook to fetch full details.
    - [ ] Display the case win rate prominently in this detail view.
- [x] Task: Add Case Win Rate to Lawyer Recommendation page (User View) 4599d98
    - [ ] Update `src/components/LawyerRecommendation.tsx` to display the case's calculated win rate from `caseData.analysis.winRate` at the top of the page, similar to `CaseAnalysis.tsx`.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Frontend UI Updates' (Protocol in workflow.md) e30814b

## Phase 2: Verification & Polish

- [x] Task: Verify win rate display across all identified views e30814b
    - [ ] Check Lawyer Marketplace (List).
    - [ ] Check Lawyer Case Detail.
    - [ ] Check User 'My Cases' list.
    - [ ] Check Case Recommendation page.
- [x] Task: Ensure consistent formatting (e.g., "85%") and fallback (e.g., "N/A") across all components. e30814b
- [x] Task: Conductor - User Manual Verification 'Phase 2: Verification & Polish' (Protocol in workflow.md) e30814b
