# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an AI-powered legal consultation platform connecting users with lawyers through AI case analysis. The system uses a points-based incentive mechanism and supports three roles: Users (普通用户), Lawyers (律师), and Admins (管理员).

## Development Commands

### Backend (Python FastAPI)

**Working Directory**: `backend/`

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

# Create admin user
uv run python create_admin.py

# Start development server
uvicorn app.main:app --reload --port 8000

# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_specific.py

# Run tests with coverage
uv run pytest --cov=app

# Linting and Formatting
uv run ruff check .
uv run ruff format .
```

### Frontend (React + Vite)

**Working Directory**: Root (`.`)

```bash
# Install dependencies
npm install

# Start development server (runs on port 5173 by default)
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

The application implements three distinct user roles with separate authentication flows and dashboards:

- **Users**: Submit cases, receive AI analysis, get lawyer recommendations
- **Lawyers**: Browse case pool, unlock case details with points, showcase expertise
- **Admins**: System management, user/lawyer management, system settings

Each role has its own:
- Auth endpoints (`/api/auth/*` for users, `/api/lawyer/auth/*` for lawyers, `/api/admin/*` for admins)
- Frontend dashboard component (`*Dashboard.tsx`)
- Auth page component (`*AuthPage.tsx`)
- Context provider (using factory pattern in `src/contexts/`)

### Backend Structure

**Core Infrastructure** (`backend/app/core/`):
- `enums.py`: Role, status, and transaction type enums (`UserRole`, `CaseStatus`, `PointTransactionType`)
- `exceptions.py`: Custom exception hierarchy (`AppException`, `ResourceNotFoundError`, etc.)
- `messages.py`: Centralized Chinese error message constants
- `business_rules.py`: Points economy constants
- `security.py`: JWT auth, password hashing (Argon2), FastAPI auth dependencies

**Services Layer** (`backend/app/services/`):
- `auth_service.py`: Unified account registration/login
- `ai_service.py`: AI case analysis (OpenAI/Gemini)
- `points/`: Comprehensive points economy system (transactions, calculation, validation)
- `email_service.py`: Async email sending
- `captcha_service.py`: Google CAPTCHA verification

**Database Layer**:
- Async SQLAlchemy 2.0 with PostgreSQL
- Models in `models.py` (core) and `point_models.py` (points system)
- Alembic for migrations in `backend/alembic/`

### Frontend Structure

**Component Organization**:
- `src/components/`: Business components
- `src/components/ui/`: Radix UI wrappers (shadcn/ui style)
- `src/hooks/`: Custom business logic hooks
- `src/contexts/`: Auth contexts using factory pattern
- `src/utils/api.ts`: Centralized API configuration

### Points System

- **User Points**: Registration (+100), check-in (+10), referrals
- **Lawyer Points**: Unlocking case details (50% of case points)
- **Transactions**: Tracked in `point_models.py` with audit trail

### AI Integration

- **OpenAI**: Primary case analysis and verdict prediction
- **Gemini**: Embedding service for vector similarity
- **Vector DB**: pgvector extension in PostgreSQL

## Key Configuration

### Backend Environment Variables (`backend/.env`)
- `DATABASE_URL`: PostgreSQL async connection string
- `SECRET_KEY`: JWT signing key
- `OPENAI_API_KEY`: Primary AI provider
- `GEMINI_API_KEY`: Embedding service
- `SMTP_*`: Email service config
- `CAPTCHA_SECRET_KEY`: Google CAPTCHA
- `CORS_ORIGINS`: Allowed origins

### Frontend Environment Variables
- `VITE_API_BASE_URL`: Backend API URL (defaults to `http://127.0.0.1:8000`)

## Testing Strategy

- **Backend**: `pytest` with `pytest-asyncio` for async tests. Uses SQLite (`aiosqlite`) for testing database and `hypothesis` for property-based testing.
- **Frontend**: `vitest` with `@testing-library/react`.

## Database Migrations

1. Modify models in `backend/app/models.py` or `backend/app/point_models.py`.
2. Generate migration: `cd backend && alembic revision --autogenerate -m "message"`
3. Apply migration: `alembic upgrade head`

## Package Management

- **Backend**: Uses `uv` (modern Python package manager). **Always use `uv sync` instead of `pip install`**.
- **Frontend**: Uses `npm`.
