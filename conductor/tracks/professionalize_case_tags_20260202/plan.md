# Plan: Professionalize Case Tags

## Phase 1: Research and Data Gathering [checkpoint: 61aa2cb]
- [x] Task: Research and extract Level 1-3 causes and codes for Civil cases (Supreme People's Court).
- [x] Task: Research and extract Level 1-2 causes and codes for Criminal cases.
- [x] Task: Research and extract Level 1-2 causes and codes for Administrative cases.
- [x] Task: Research and extract Level 1-2 causes and codes for Execution and State Compensation.
- [ ] Task: Conductor - User Manual Verification 'Research and Data Gathering' (Protocol in workflow.md)

## Phase 2: Implementation (TDD) [checkpoint: 69e4fce]
- [x] Task: Write a validation script `tests/validate_cases_tags.py` to check for bracketed codes and proper nesting in `cases_tags.md`.
- [x] Task: Update Civil cases section in `cases_tags.md` with new codes and hierarchy.
- [x] Task: Update Criminal cases section in `cases_tags.md` with new codes and hierarchy.
- [x] Task: Update Administrative, Execution, and State Compensation sections in `cases_tags.md`.
- [x] Task: Run validation script and ensure all sections pass.
- [x] Task: Conductor - User Manual Verification 'Implementation (TDD)' (Protocol in workflow.md)

## Phase 3: Final Review and Cleanup [checkpoint: 2ac5233]
- [x] Task: Perform a final manual proofread of `cases_tags.md` for terminology accuracy.
- [x] Task: Remove any obsolete "historical" categories unless explicitly required for context.
- [x] Task: Conductor - User Manual Verification 'Final Review and Cleanup' (Protocol in workflow.md)
