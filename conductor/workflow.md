# Development Workflow

## 1. Task Management
-   **Structure:** Work is organized into **Tracks**. Each track has a `spec.md` (requirements) and `plan.md` (implementation steps).
-   **Status:** Update the `plan.md` status markers `[ ]` to `[x]` as you complete tasks.

## 2. Implementation Cycle
For each task in `plan.md`:
1.  **Context:** Read the relevant `spec.md` and codebase files.
2.  **Test:** Create or update tests to define the expected behavior (TDD is encouraged).
3.  **Implement:** Write the code to fulfill the task requirements.
4.  **Verify:** Run tests to ensure correctness.
    -   **Requirement:** Code coverage should be **>80%**.
5.  **Refactor:** Clean up code and improve readability.

## 3. Version Control
-   **Commit Granularity:** Commit changes after **every task** completion.
-   **Commit Messages:** Use semantic commit messages (e.g., `feat: add user login`, `fix: resolve db connection error`).
-   **Task Summaries:** Use `git notes` to attach a summary of the work done to the commit.

## 4. Phase Verification
-   **Checkpoint:** At the end of each major phase in the plan, perform a manual verification of the features.
-   **Protocol:** Review the `spec.md` against the working software to ensure all requirements are met.
