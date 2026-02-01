# Specification: Conditional Backend Deployment based on Git Status

## Overview
Currently, the backend deployment process runs all tasks regardless of whether there are new changes. This track aims to optimize the Ansible `backend` role by checking if the remote server's repository is behind the origin. If no new commits are found, subsequent backend tasks (pulling, dependency updates, migrations, service restarts) should be skipped.

## Functional Requirements
- **Git Status Check**: The Ansible backend role must fetch latest metadata from origin and determine if the local branch on the server is behind.
- **Conditional Backend Execution**: 
    - If behind origin: Proceed with `git pull`, `uv sync`, `alembic upgrade`, and `systemd` restart.
    - If up-to-date: Skip these tasks.

## Technical Details
- **Tool**: Ansible
- **Target Files**: `deploy/roles/backend/tasks/main.yml` (and related files in that role).
- **Logic**: 
    1. `git fetch` to get latest info.
    2. Compare local HEAD with origin branch.
    3. Register a variable (e.g., `backend_needs_update`).
    4. Apply `when: backend_needs_update` to all deployment-heavy tasks.

## Acceptance Criteria
- [ ] Running the deployment when the backend code is up-to-date skips the `git pull` and service management tasks.
- [ ] Running the deployment when new commits exist correctly triggers the full backend update cycle.

## Out of Scope
- Updates to the `frontend`, `nginx`, `common`, or `uv_setup` roles.
- Any changes outside of the `deploy/roles/backend` directory.
