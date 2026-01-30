# Track Specification: Ansible Deployment Playbook

## Overview
This track involves creating a production-ready deployment system using Ansible. The goal is to automate the deployment of the AI Legal Assistant (Frontend and Backend) to a remote Ubuntu server, ensuring consistency, reliability, and ease of updates.

## Functional Requirements
- **Directory Structure**: Create a `deploy/` directory at the project root to house all Ansible-related files (playbooks, inventory, roles, group_vars).
- **Environment Management**:
    - Install and configure `uv` on the target server.
    - Create and manage an independent Python virtual environment for the FastAPI backend using `uv sync`.
- **Backend Deployment**:
    - Pull the latest backend code.
    - Manage environment variables via a `.env` template.
    - Configure and manage the FastAPI service using Systemd.
- **Frontend Deployment**:
    - Build the React application locally or on the server.
    - Serve the static files via Nginx.
- **Reverse Proxy**:
    - Configure Nginx to route traffic to the static frontend and proxy API requests to the FastAPI backend.
    - Ensure unified access via a single port (80).
- **Security**:
    - Basic server hardening (e.g., firewall configuration via UFW).
    - Running services under a dedicated non-root user.

## Non-Functional Requirements
- **Idempotency**: Playbooks must be safe to run multiple times without causing unintended side effects.
- **Modularity**: Use Ansible roles to separate concerns (e.g., common, nginx, backend, frontend).
- **Maintainability**: Use clear variables and templates to make the playbook adaptable to different environments.

## Acceptance Criteria
- Running the Ansible playbook successfully deploys the entire application to a fresh Ubuntu 22.04/24.04 server.
- The frontend is accessible via the server's IP/domain on port 80.
- The backend API responds correctly at the `/api` endpoint.
- The backend is confirmed to be running within a `uv`-managed virtual environment.
- The deployment process does not require manual intervention after the initial inventory configuration.

## Out of Scope
- **Database Deployment**: The PostgreSQL database is assumed to be managed externally or already present.
- **SSL/HTTPS**: Deployment is limited to HTTP as per current requirements.
- **CI/CD Integration**: Setting up GitHub Actions or other CI pipelines (can be a separate track).
