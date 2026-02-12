# AI Legal Assistant Deployment Guide

This directory contains the Ansible playbooks and roles required to deploy the AI Legal Assistant (Frontend + Backend) to a remote Ubuntu server.

## Prerequisites

### Local Machine (Controller)
- **Ansible**: You need Ansible installed on your machine.
  ```bash
  pip install ansible
  ```
- **Node.js & npm**: Required to build the frontend locally before syncing.
- **rsync**: Required by Ansible's `synchronize` module.
- **SSH Access**: You must have SSH access to the target server(s) using an SSH key.

### Target Server
- **OS**: Ubuntu 22.04 LTS or 24.04 LTS (recommended).
- **Access**: Root or sudo user access.
- **Git SSH Key**: The `deploy_user` on the server must have an SSH key authorized to pull from your repository (`git@10.241.9.42:/home/git/Ai.git`).
- **Clean State**: Preferably a fresh server install to avoid conflicts.

## Configuration

### 1. Inventory
Edit `deploy/inventory.ini` to add your server's details. You can specify a custom SSH port and the path to your local private key here:

```ini
[web]
# Basic example
203.0.113.10 ansible_user=ubuntu

# Example with custom SSH port and specific private key path
203.0.113.10 ansible_user=ubuntu ansible_port=2222 ansible_ssh_private_key_file=~/.ssh/my_deploy_key
```
*Note: If you are connecting as root initially, the playbook will create a dedicated `deploy_user` (default: `ubuntu`) for subsequent tasks.*

### 2. General Settings
Review `deploy/group_vars/all.yml` to configure general deployment settings:
- `domain_name`: Your domain (e.g., `legal-ai.example.com`) or `_` for IP-only access.
- `deploy_user`: The user that will own the application files (default: `ubuntu`).

### 3. Secrets & Environment Variables
**CRITICAL:** You must provide sensitive environment variables for the backend. Do **NOT** commit actual secrets to version control.

For a full list of available environment variables and their descriptions, please refer to the [CONFIGURATION.md](../CONFIGURATION.md) at the project root.

You can provide these in a few ways:

**Option A: Create a `deploy/group_vars/secrets.yml` (Recommended for simple setups)**
1. Create the file: `touch deploy/group_vars/secrets.yml`
2. Add the following variables (add this file to `.gitignore`):

```yaml
backend_database_url: "postgresql+asyncpg://user:pass@db-host:5432/dbname"
backend_secret_key: "your-super-secret-key"
backend_openai_api_key: "sk-..."
backend_openai_base_url: "https://api.openai.com/v1" # Optional
backend_openai_model: "gpt-4" # Optional

# SMTP Settings
smtp_host: "smtp.gmail.com"
smtp_port: 587
smtp_user: "your-email@gmail.com"
smtp_password: "your-app-password"
smtp_from_email: "your-email@gmail.com"
smtp_tls: true
```

**Option B: Ansible Vault (Production Secure)**
Encrypt your secrets file:
```bash
ansible-vault create deploy/group_vars/secrets.enc.yml
# (Add the same variables as above)
```

## Deployment

To deploy the application, run the `site.yml` playbook.

**Using Command Line Arguments for SSH:**
Instead of editing `inventory.ini`, you can also specify the SSH key and port directly in the command:
```bash
ansible-playbook -i deploy/inventory.ini deploy/site.yml \
  --private-key=~/.ssh/id_rsa \
  -e "ansible_port=2222"
```

**If using a plain `secrets.yml`:**
```bash
ansible-playbook -i deploy/inventory.ini deploy/site.yml
```

**If using Ansible Vault:**
```bash
ansible-playbook -i deploy/inventory.ini deploy/site.yml --ask-vault-pass
```

## What This Playbook Does

1.  **Common Setup**: Updates `apt`, installs essential tools (git, curl), and configures UFW firewall (allows SSH, HTTP).
2.  **UV Setup**: Installs `uv` (Python package manager) for the deployment user.
3.  **Nginx**: Installs Nginx and configures it as a reverse proxy:
    - Serves Frontend static files from `/home/ubuntu/ai_legal_assistant/frontend/dist`
    - Proxies `/api` requests to the Backend (port 8000).
4.  **Backend**:
    - Syncs source code to the server.
    - Generates `.env` from your provided secrets.
    - Installs dependencies using `uv sync`.
    - Sets up a Systemd service (`backend.service`) to keep the API running.
5.  **Frontend**:
    - Installs Node.js and npm.
    - Syncs source code.
    - Builds the React application on the server (`npm run build`).

## Maintenance

**Selective Deployment (Tags):**
You can deploy specific parts of the application using Ansible tags.

*   **Deploy everything (Default):**
    ```bash
    ansible-playbook -i deploy/inventory.ini deploy/site.yml
    ```

*   **Deploy ONLY Backend and Frontend (Code updates):**
    ```bash
    ansible-playbook -i deploy/inventory.ini deploy/site.yml --tags "backend,frontend"
    ```

*   **Deploy ONLY Backend:**
    ```bash
    ansible-playbook -i deploy/inventory.ini deploy/site.yml --tags "backend"
    ```

*   **Deploy ONLY Frontend:**
    ```bash
    ansible-playbook -i deploy/inventory.ini deploy/site.yml --tags "frontend"
    ```

**Redeploying Code Changes:**
You can re-run the playbook at any time. It handles updates idempotently.
```bash
ansible-playbook -i deploy/inventory.ini deploy/site.yml
```

**Restarting Services:**
Services (Nginx, Backend) are automatically restarted if their configuration or code changes.
