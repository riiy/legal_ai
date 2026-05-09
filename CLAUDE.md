# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI-powered legal consultation platform (AI 法律咨询助手) connecting users with lawyers through AI-driven case analysis. Features a points-based incentive mechanism and supports three roles: Users (普通用户), Lawyers (律师), and Admins (管理员).

**Key Features**:
- 4-Step Intelligent Triage: Problem description → Evidence submission → AI analysis → Lawyer recommendation
- AI Case Analysis: Win rate prediction, legal reasoning, case summary, simulated verdict, next steps
- Similar Case Search: Semantic search powered by vector embeddings (pgvector)
- Multi-layer Security: Argon2 password hashing, JWT auth, Google CAPTCHA, rate limiting

## Development Commands

### Backend (Working Directory: `backend/`)

```bash
# Install dependencies and sync environment
uv sync

# Run database migrations
alembic upgrade head

# Create a new migration after model changes
alembic revision --autogenerate -m "description"

# Seed initial data
uv run python seed_settings.py
uv run python seed_lawyers.py
uv run python create_admin.py

# Start development server
uvicorn app.main:app --reload --port 8000

# Run all tests
uv run pytest
uv run pytest tests/test_specific.py    # Single test file
uv run pytest --cov=app                 # With coverage

# Linting, Formatting, and Type Checking
uv run ruff check .
uv run ruff format .
uv run mypy .

# Install pre-commit hooks (runs ruff, mypy, frontend lint on commit)
uv run pre-commit install
```

### Frontend (Working Directory: Root `.`)

```bash
# Install dependencies
npm install

# Start development server (runs on port 3000 with API proxy to localhost:8000)
npm run dev

# Build for production
npm run build

# Run tests
npm run test
npm run test -- --watch

# Linting and Formatting
npm run lint
npm run format
```

## Architecture

### Multi-Role System

Three distinct user roles with separate authentication flows and dashboards:

| Role | Purpose | Auth Endpoints |
|------|---------|----------------|
| **Users** | Submit cases, receive AI analysis, get lawyer recommendations | `/api/auth/*` |
| **Lawyers** | Browse case pool, unlock details with points, showcase expertise | `/api/lawyer/auth/*` |
| **Admins** | System management, user/lawyer oversight, configuration | `/api/admin/*` |

Each role has its own:
- Frontend dashboard component (`*Dashboard.tsx`)
- Auth page component (`*AuthPage.tsx`)
- Context provider (factory pattern in `src/contexts/`)

### Backend Structure

```
backend/app/
├── core/                   # Core infrastructure
│   ├── enums.py           # UserRole, CaseStatus, PointTransactionType
│   ├── exceptions.py      # AppException hierarchy
│   ├── messages.py        # Centralized Chinese error messages
│   ├── business_rules.py  # Points economy constants
│   ├── security.py        # JWT, Argon2, auth dependencies
│   └── prompts/           # YAML prompt templates + registry.json
├── api/                   # API routes (13 modules)
│   ├── auth.py            # User authentication
│   ├── cases.py           # Case CRUD & AI analysis
│   ├── admin/             # Admin dashboard (users, lawyers, stats)
│   ├── lawyer.py          # Lawyer certification
│   ├── points.py          # Points operations
│   └── ...
├── services/              # Business logic layer
│   ├── ai_service.py      # AI analysis (OpenAI/Gemini)
│   ├── auth_service.py    # Unified registration/login
│   ├── points/            # Points system (transactions, validation, etc.)
│   ├── email_service.py   # Async email sending
│   └── recommendation/    # Scorer-based lawyer recommendation engine
├── models/                # SQLAlchemy models (domain-organized)
└── schemas/               # Pydantic schemas
```

### Frontend Structure

```
src/
├── components/
│   ├── ui/                # Radix UI wrappers (shadcn/ui style)
│   ├── *Dashboard.tsx     # Role-specific dashboards
│   └── *AuthPage.tsx      # Role-specific auth pages
├── contexts/              # Auth contexts (factory pattern)
├── hooks/                 # Custom business logic hooks
├── features/              # Feature modules (admin, auth, landing, lawyer, user)
└── utils/                 # API config & utilities
```

**Import alias**: `@` maps to `./src` (configured in `vite.config.ts`).

**Dev proxy**: Vite proxies `/api` requests to `http://localhost:8000` in development, so the frontend dev server runs on port 3000 while the backend runs on 8000.

### Deploy (`deploy/`)

Ansible-based deployment configuration (see `CONFIGURATION.md` for variable mappings). Uses `group_vars` for configuration and `roles` for modular playbooks.

## Key Configuration

### Backend Environment Variables (`backend/.env`)

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL async connection string (asyncpg) |
| `SECRET_KEY` | JWT signing key |
| `OPENAI_API_KEY` | Primary AI provider |
| `GEMINI_API_KEY` | Embedding service |
| `AI_PROVIDER` | `openai` or `gemini` |
| `SMTP_*` | Email service config |
| `CAPTCHA_SECRET_KEY` | Google CAPTCHA |
| `CORS_ORIGINS` | Allowed origins |

See `CONFIGURATION.md` for full details.

### Frontend Environment Variables

| Variable | Description |
|----------|-------------|
| `VITE_API_BASE_URL` | Backend API URL (default: `http://127.0.0.1:8000`) |
| `VITE_RECAPTCHA_SITE_KEY` | Google reCAPTCHA site key |

## Points System

| Scenario | User Points | Lawyer Points |
|----------|-------------|---------------|
| Registration | +100 | +1000 |
| Daily Check-in | +10 | +10 |
| Referral (user) | +50 | +50 |
| Referral (lawyer) | +200 | +200 |
| AI Analysis | -ceil(tokens/1000) | - |
| Unlock Case Detail | - | -50% of case value |

See `points-service.md` for complete rules.

## AI Integration

- **OpenAI**: Primary case analysis and verdict prediction
- **Gemini**: Embedding service for vector similarity
- **Vector DB**: pgvector extension in PostgreSQL

### Prompt Engineering (YAML Assets)

The project uses industrial-grade prompt management:
- **Location**: `backend/app/core/prompts/`
- **Format**: YAML files with Jinja2 templates
- **Registry**: `registry.json` tracks versions and metrics
- **Workflow**: Never edit in-place. Create new version → Update `ai_service.py` route → Sync registry → Run tests

See `prompt-engineering.md` for the complete workflow.

## Testing Strategy

- **Backend**: `pytest` with `pytest-asyncio` for async tests. Uses SQLite (`aiosqlite`) for isolated DB tests and `hypothesis` for property-based testing.
- **Frontend**: `vitest` with `@testing-library/react`.

## Database Migrations

1. Modify models in `backend/app/models/` package.
2. Generate migration: `cd backend && alembic revision --autogenerate -m "message"`
3. Apply migration: `alembic upgrade head`

## Package Management

- **Backend**: Uses `uv` (modern Python package manager). **Always use `uv sync` instead of `pip install`**.
- **Frontend**: Uses `npm`.

## Key Development Conventions

- **TypeScript**: Strict mode enabled. No unused locals/parameters.
- **Python**: Ruff for linting/formatting. Line length 120.
- **Pre-commit Hooks**: Auto-run on staged files (trailing whitespace, ruff check/format, mypy type check, frontend lint-staged).
- **Async First**: Backend is strictly asynchronous. Always use `AsyncSession` and `await` for I/O operations.
