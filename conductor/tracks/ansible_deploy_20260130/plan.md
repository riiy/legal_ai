# Implementation Plan: Ansible Deployment Playbook

This plan outlines the steps to create an automated deployment system using Ansible for the AI Legal Assistant.

## Phase 1: Foundation and Directory Structure [checkpoint: 7ed6f01]
- [x] Task: Initialize `deploy/` directory structure (de83e96)
    - [x] Create `deploy/` root directory
    - [x] Create subdirectories: `deploy/roles`, `deploy/group_vars`, `deploy/templates`
    - [x] Create placeholder `deploy/inventory.ini` and `deploy/site.yml`
- [x] Task: Define common variables and inventory (35fdac8)
    - [x] Define server IP, deployment user, and paths in `deploy/group_vars/all.yml`
    - [x] Configure `deploy/inventory.ini` with target host details
- [x] Task: Conductor - User Manual Verification 'Phase 1: Foundation and Directory Structure' (Protocol in workflow.md)

## Phase 2: Server Provisioning (Role: common & nginx) [checkpoint: cb54e0d]
- [x] Task: Implement `common` role (5143706)
    - [x] Update apt cache and install basic dependencies (git, curl, build-essential)
    - [x] Configure UFW to allow SSH and HTTP
    - [x] Create a dedicated deployment user with sudo privileges
- [x] Task: Implement `uv_setup` role (3551434)
    - [x] Download and install `uv` on the target server
    - [x] Verify `uv` installation and path configuration
- [x] Task: Implement `nginx` role (79530c4)
    - [x] Install Nginx
    - [x] Create Nginx configuration template for the reverse proxy
    - [x] Enable the site and restart Nginx
- [x] Task: Conductor - User Manual Verification 'Phase 2: Server Provisioning' (Protocol in workflow.md)

## Phase 3: Backend Deployment (Role: backend) [checkpoint: 14e9ad0]
- [x] Task: Implement `backend` role (58a586c)
    - [x] Clone/Sync backend source code to the server
    - [x] Generate `.env` from template using Ansible `template` module
    - [x] Use `uv sync` to create the virtual environment and install dependencies
- [x] Task: Configure Systemd service for Backend (a3f0cf9)
    - [x] Create a Systemd unit file template for the FastAPI service
    - [x] Deploy the unit file and enable/start the service
- [x] Task: Conductor - User Manual Verification 'Phase 3: Backend Deployment' (Protocol in workflow.md)

## Phase 4: Frontend Deployment (Role: frontend) [checkpoint: 9077a28]
- [x] Task: Implement `frontend` role (ed57cb5)
    - [x] Sync frontend source code to the server
    - [x] Install Node.js and npm (if building on server) or sync pre-built assets
    - [x] Run `npm install` and `npm run build` (if building on server)
    - [x] Ensure build artifacts are in the correct directory for Nginx
- [x] Task: Conductor - User Manual Verification 'Phase 4: Frontend Deployment' (Protocol in workflow.md)

## Phase 5: Orchestration and Final Verification [checkpoint: 04fb5c6]
- [x] Task: Create main playbook `site.yml` (b30b196)
    - [x] Assemble roles in order: common, uv_setup, nginx, backend, frontend
- [x] Task: Perform end-to-end deployment test (04fb5c6)
    - [x] Run the full playbook against a test Ubuntu server
    - [x] Verify frontend access via port 80
    - [x] Verify backend API connectivity
- [x] Task: Conductor - User Manual Verification 'Phase 5: Orchestration and Final Verification' (Protocol in workflow.md)
