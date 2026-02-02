# Specification: Update Lawyer Expertise Areas to Match Case Tags

## Overview
Update the lawyer profile system to allow lawyers to select their professional expertise from the full range of case causes defined in `cases_tags.md`. This ensures that the platform's case-matching logic aligns perfectly with the standard legal classifications.

## Functional Requirements
1.  **Metadata API:** Implement a new backend endpoint (e.g., `/api/settings/case-tags`) that parses the `cases_tags.md` file and returns its hierarchical structure as JSON.
2.  **Expertise Selection UI:** Update the Lawyer profile settings page to replace the limited, hardcoded specialty list with a multi-select component populated by the new API.
    *   The UI should display flattened strings for clarity (e.g., `[Part 1] Personality Rights > Life Rights`).
3.  **Data Persistence:** When a lawyer saves their profile, the selected expertise areas (leaf-node strings) should be stored in the existing `specialties` field of the Lawyer model.
4.  **Integration:** Ensure the case recommendation logic uses these updated categories when suggesting cases to lawyers.

## Non-Functional Requirements
*   **Performance:** The `cases_tags.md` file should be parsed once at startup or cached to avoid repeated disk I/O.
*   **Consistency:** The UI must maintain the standard `[Code] Name` formatting defined in `cases_tags.md`.

## Acceptance Criteria
*   New API endpoint returns the complete hierarchy from `cases_tags.md`.
*   Lawyers can select any specific case cause as an expertise area in their profile settings.
*   Selected specialties are correctly saved to and loaded from the database.
*   The UI handles the expanded list of hundreds of tags gracefully (e.g., via search/filtering in the dropdown).

## Out of Scope
*   Redesigning the database schema for specialties (staying with leaf-node strings).
*   Automatic migration of existing lawyers' specialties (they will update manually).
