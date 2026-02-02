# Specification: Professionalize Case Tags

## Overview
Update the `cases_tags.md` file to reflect a professional, standard classification of legal causes of action in China. This involves aligning with the Supreme People's Court's official regulations, expanding the hierarchy to include detailed sub-causes (Levels 2 and 3), and including official codes.

## Functional Requirements
1.  **Source of Truth:** The content must strictly follow the latest "Provisions on the Cause of Action of Civil Cases" (民事案件案由规定) and relevant Criminal/Administrative regulations.
2.  **Hierarchy:** Expand the current flat or high-level list to include Level 2 and Level 3 sub-causes.
3.  **Codes:** Add official case cause codes (where available or standard numbering) in brackets `[]` before the cause name.
4.  **Formatting:** Use a nested Markdown list structure:
    *   Format: `- [Code] Cause Name`
    *   Example:
        ```markdown
        - [01] 人格权纠纷
          - [010] 一般人格权纠纷
          - [011] 生命权、身体权、健康权纠纷
        ```

## Non-Functional Requirements
*   **Accuracy:** Legal terminology must be exact and match official documents.
*   **Readability:** Indentation must be consistent for proper nesting.

## Acceptance Criteria
*   `cases_tags.md` is completely rewritten with the new structure.
*   Major categories (Civil, Criminal, Administrative, State Compensation, Execution) are covered.
*   At least 2 levels of depth are provided for each main category.
*   Codes are included in the specified bracket format.

## Out of Scope
*   Adding every single leaf-node cause if it exceeds reasonable length for a markdown reference (focus on Level 1-3).
*   Database schema changes.
