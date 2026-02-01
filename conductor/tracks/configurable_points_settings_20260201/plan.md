# Implementation Plan - Configurable Points System Settings

## Phase 1: Backend Infrastructure & Data Model [checkpoint: de73a01]
- [x] Task: Create `SystemSetting` DB model (key, value, type, description, is_active) and `SystemSettingLog` (admin_id, key, old_value, new_value, timestamp).
    - [x] Sub-task: Write migration script.
- [x] Task: Create `SettingsService` with caching strategy (Redis or in-memory LRU) and fallback logic.
    - [x] Sub-task: Test service methods (get, set, bulk_update).
- [x] Task: Create `SettingsAPI` for Admin use.
    - [x] Sub-task: `GET /admin/settings` - List all settings.
    - [x] Sub-task: `PUT /admin/settings` - Bulk update settings with validation.
    - [x] Sub-task: `GET /admin/settings/logs` - View audit logs.
- [x] Task: Seed initial data.
    - [x] Sub-task: Create migration/script to populate `SystemSetting` table with existing hardcoded constants (User Reg Bonus, Lawyer Reg Bonus, etc.).
- [x] Task: Conductor - User Manual Verification 'Backend Infrastructure & Data Model' (Protocol in workflow.md)

## Phase 2: Backend Logic Migration [checkpoint: a4bbe52]
- [x] Task: Refactor `AuthService` (User Registration) to use `SettingsService` for bonus points.
    - [x] Sub-task: Update tests to mock `SettingsService`.
- [x] Task: Refactor `LawyerService` (Lawyer Registration) to use `SettingsService` for bonus points.
    - [x] Sub-task: Update tests.
- [x] Task: Refactor `InvitationService` to use `SettingsService` for invite rewards.
    - [x] Sub-task: Update tests.
- [x] Task: Refactor `DailyCheckinService` to use `SettingsService`.
    - [x] Sub-task: Update tests.
- [x] Task: Refactor `CaseService` & `AIAnalysisService` for consumption rules (Token cost, Unlock ratio).
    - [x] Sub-task: Update tests to ensure cost calculation respects dynamic settings.
- [x] Task: Conductor - User Manual Verification 'Backend Logic Migration' (Protocol in workflow.md)

## Phase 3: Admin Frontend Implementation [checkpoint: 08989cb]
- [x] Task: Create API client methods for Settings (`fetchSettings`, `updateSettings`, `fetchSettingLogs`).
- [x] Task: Implement `SettingsPage` in Admin Dashboard.
    - [x] Sub-task: UI layout with table/list of settings.
    - [x] Sub-task: Edit functionality (Inline or Modal).
    - [x] Sub-task: Validation feedback display.
- [x] Task: Implement `AuditLogViewer` component in Admin Dashboard.
- [x] Task: Conductor - User Manual Verification 'Admin Frontend Implementation' (Protocol in workflow.md)

## Phase 4: Integration & Final Polish
- [ ] Task: End-to-End Test: Admin changes "User Registration Bonus", New User registers, Verify points.
- [ ] Task: End-to-End Test: Admin changes "Token Cost", User analyzes case, Verify point deduction.
- [ ] Task: Performance verify (Check cache hit rates if possible, or ensure no N+1 queries).
- [ ] Task: Conductor - User Manual Verification 'Integration & Final Polish' (Protocol in workflow.md)
