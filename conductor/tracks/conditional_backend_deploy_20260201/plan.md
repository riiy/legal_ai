# Implementation Plan: Conditional Backend Deployment based on Git Status

Optimize the Ansible backend deployment by only running heavy tasks (pull, build, migrate, restart) when the remote repository is behind its origin.

## Phase 1: Analysis and Implementation [checkpoint: 1ed5970]

- [x] Task: Read current backend deployment tasks 1af767f
    - Analyze `deploy/roles/backend/tasks/main.yml` to identify all tasks that should be conditional.
- [x] Task: Implement Git status check logic 2ba853e
    - Add a task to `deploy/roles/backend/tasks/main.yml` that performs a `git fetch`.
    - Add a task to compare `HEAD` with `origin/{{ branch }}` and register a boolean variable `backend_needs_update`.
- [x] Task: Apply conditional execution to backend tasks 2ba853e
    - Add `when: backend_needs_update` to tasks involving `git pull`, `uv sync`, `alembic upgrade`, and `systemd` service management.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Analysis and Implementation' (Protocol in workflow.md) 1ed5970

## Phase 2: Verification [checkpoint: 2d78354]

- [x] Task: Verify deployment skips when up-to-date 6a2b8dd
    - Run the deployment playbook on a server that is already updated.
    - Confirm that heavy tasks are marked as "skipped".
- [x] Task: Verify deployment executes when behind origin 6a2b8dd
    - Push a dummy commit to origin (or use an older version on the server).
    - Run the deployment playbook.
    - Confirm that heavy tasks are executed as expected.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Verification' (Protocol in workflow.md) 2d78354
