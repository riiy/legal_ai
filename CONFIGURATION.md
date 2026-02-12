# Project Configuration Guide

This document provides a comprehensive overview of the environment variables and configuration settings used in the AI Legal Assistant project.

## 📁 Backend Configuration (.env)

The backend is built with FastAPI and uses Pydantic Settings for configuration. Create a `.env` file in the `backend/` directory.

### 🗄️ Database
| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string (asyncpg). | `postgresql+asyncpg://postgres:postgres@localhost:5432/legal_ai` |
| `ECHO_SQL` | If `True`, SQL statements will be logged. | `False` |
| `DB_POOL_SIZE` | Database connection pool size. | `10` |
| `DB_MAX_OVERFLOW` | Maximum number of connections allowed beyond the pool size. | `20` |
| `DB_POOL_TIMEOUT` | Seconds to wait for a connection from the pool. | `30` |

### 🔒 Security
| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | **Required.** Secret key for JWT signing and session security. | - |
| `ENVIRONMENT` | Deployment environment (`development` or `production`). | `development` |
| `CORS_ORIGINS` | Comma-separated list of allowed origins. | `http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000` |

### 🤖 AI Integration
The system supports both OpenAI and Google Gemini providers.

| Variable | Description | Default |
|----------|-------------|---------|
| `AI_PROVIDER` | AI provider to use (`openai` or `gemini`). | `openai` |
| `OPENAI_API_KEY` | API key for OpenAI services. | - |
| `OPENAI_BASE_URL` | Base URL for OpenAI API (useful for proxies). | `https://api.openai.com/v1` |
| `OPENAI_MODEL` | Model to use for text generation (e.g., `gpt-4o`). | `gpt-4` |
| `GEMINI_API_KEY` | API key for Google Gemini services. | - |
| `GEMINI_MODEL` | Model to use for Gemini (e.g., `gemini-2.0-flash`). | `gemini-2.0-flash` |

#### 🧬 Embedding Settings
Used for semantic search in the Legal Case Library. If not specified, the system defaults to OpenAI settings.

| Variable | Description | Default |
|----------|-------------|---------|
| `EMBEDDING_API_KEY` | API key for the embedding provider. | Same as `OPENAI_API_KEY` |
| `EMBEDDING_BASE_URL` | Base URL for the embedding provider. | Same as `OPENAI_BASE_URL` |
| `EMBEDDING_MODEL` | Embedding model identifier. | `text-embedding-3-small` |

### 📧 Email (SMTP)
| Variable | Description | Default |
|----------|-------------|---------|
| `SMTP_HOST` | SMTP server hostname. | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP server port. | `587` |
| `SMTP_USER` | SMTP username (usually an email address). | - |
| `SMTP_PASSWORD` | SMTP password or App Password. | - |
| `SMTP_FROM_EMAIL` | The "From" address for sent emails. | - |
| `SMTP_TLS` | Enable TLS for the connection. | `True` |

---

## 🌐 Frontend Configuration (.env)

The frontend is built with React/Vite. Create a `.env` file in the project root.

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | The base URL for the Backend API. | `http://127.0.0.1:8000` |
| `VITE_RECAPTCHA_SITE_KEY` | Google reCAPTCHA v2/v3 site key. | - |

---

## 🚀 Deployment (Ansible)

When deploying using the Ansible playbooks in `deploy/`, configuration is managed via `group_vars`.

### `deploy/group_vars/all.yml`
- `domain_name`: Your site domain or `_` for IP-based access.
- `deploy_user`: The Linux user that runs the application (default: `ubuntu`).

### `deploy/group_vars/secrets.yml` (Sensitive)
These correspond to the Backend environment variables but are prefixed for Ansible:
- `backend_database_url`
- `backend_secret_key`
- `backend_openai_api_key`
- `smtp_host`, `smtp_port`, `smtp_user`, `smtp_password`, `smtp_from_email`, `smtp_tls`
