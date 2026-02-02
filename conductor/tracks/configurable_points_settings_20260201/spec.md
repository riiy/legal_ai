# Specification: Configurable Points System Settings

## Overview
This track aims to move hardcoded points system values (registration bonuses, invitation rewards, check-in points, token costs, and unlock ratios) into a database-backed configuration system. This allows administrators to adjust the platform economy dynamically via the Admin Dashboard without code changes or deployments.

## Functional Requirements
- **Configuration Storage**: Create a database table `system_settings` or similar to store key-value pairs for points-related constants.
- **Admin Management UI**: Implement a flat list in the Admin Dashboard where administrators can view and edit all point settings.
- **Dynamic Application**: Update the backend logic (user registration, lawyer registration, invitation system, daily check-in, AI analysis, and case unlocking) to fetch values from the database instead of using constants.
- **Validation**:
    - Ensure all numeric settings are non-negative.
    - Validate data types (integers for points, floats/decimals for ratios).
- **Audit Logging**: Maintain a log of changes to system settings, including the admin ID, the setting key, old value, new value, and timestamp.

## Non-Functional Requirements
- **Performance**: Implement caching (e.g., in-memory or Redis) for these settings to avoid redundant database queries on every point-related transaction.
- **Reliability**: Provide "fallback" or default values in the code in case the database entry is missing.

## Acceptance Criteria
- Admin can change the "New User Registration" bonus from 100 to 150 in the UI, and a new user immediately receives 150 points upon signup.
- Attempting to set a reward to a negative number returns a validation error.
- Every change to a setting is recorded in an audit log table.
- Points calculations (e.g., case unlock costs) correctly use the updated ratios/multipliers from the database.

## Out of Scope
- Configurable settings for features unrelated to the points system.
- Advanced visualization of point economy trends (this is a separate analytics task).
