# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an AI-powered legal consultation platform connecting users with lawyers through AI case analysis. The system uses a points-based incentive mechanism and supports three roles: Users (普通用户), Lawyers (律师), and Admins (管理员).

## Development Commands

### Backend (Python FastAPI)

```bash
cd backend

# Install dependencies and sync environment
uv sync

# Run database migrations
alembic upgrade head

# Create a new migration after model changes
alembic revision --autogenerate -m "description"

# Seed initial data
uv run python seed_settings.py
uv run python seed_lawyers.py

# Start development server
uvicorn app.main:app --reload --port 8000

# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_specific.py

# Run tests with coverage
uv run pytest --cov=app
```

### Frontend (React + Vite)

```bash
# Install dependencies
npm install

# Start development server (runs on port 5173 by default)
npm run dev

# Build for production
npm run build

# Run tests
npm run test

# Run tests in watch mode
npm run test -- --watch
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
- `enums.py`: Role, status, and transaction type enums (`UserRole`, `CaseStatus`, `PointTransactionType`, etc.)
- `exceptions.py`: Custom exception hierarchy (`AppException` base, `ResourceNotFoundError`, `InsufficientPointsError`, etc.)
- `messages.py`: Centralized Chinese error message constants
- `business_rules.py`: Points economy constants (`USER_REGISTRATION_POINTS`, `TOKENS_PER_POINT`, etc.)
- `constants.py`: API constants (pagination defaults)
- `security.py`: JWT auth, password hashing (Argon2), FastAPI auth dependencies (`get_current_user`, `get_current_lawyer`, `get_current_admin`)

**Utilities** (`backend/app/utils/`):
- `db_utils.py`: `get_or_404()` generic query helper, `get_by_role_and_email()`
- `datetime_utils.py`: `ensure_utc_aware()`, `is_within_cooldown()`
- `validation_utils.py`: `get_model_by_role()` for role-to-model mapping

**API Layer** (`backend/app/api/`):
- 13 router modules organized by domain
- Admin endpoints split into sub-package (`admin/auth.py`, `admin/users.py`, `admin/lawyers.py`, `admin/cases.py`, `admin/stats.py`)
- All routers registered in `app/main.py` with `/api` prefix

**Services Layer** (`backend/app/services/`):
- `auth_service.py`: Unified `register_account()` and `login_account()` for both users and lawyers
- `ai_service.py`: AI case analysis using OpenAI and Google Gemini APIs
- `points/` package: Points economy system split into focused modules:
  - `common.py`: Base class with account CRUD and retry logic
  - `transaction_service.py`: Point add/consume with audit logging
  - `invitation_service.py`: Invitation code generation and usage
  - `checkin_service.py`: Daily check-in logic
  - `calculation_service.py`: Case point calculations, unlock logic
  - `validation_service.py`: Balance validation and constraints
  - `integrity_service.py`: Data consistency auditing
  - `enhanced_operations.py`: Atomic operations and rollback
- `email_service.py`: Async email sending with retry mechanism
- `captcha_service.py`: Google CAPTCHA verification

**Database Layer**:
- Async SQLAlchemy 2.0 with PostgreSQL
- Models split across `models.py` (core entities) and `point_models.py` (points system), both with type annotations and docstrings
- `database.py` manages async session configuration
- Alembic for migrations in `backend/alembic/`

**Backward Compatibility**:
- `app/auth_utils.py` re-exports from `app/core/security.py`
- `app/services/point_service.py` re-exports from `app/services/points/`

### Frontend Structure

**Component Organization**:
- Business components in `src/components/` (32+ files)
- UI primitives in `src/components/ui/` (48+ Radix UI wrappers)
- Component tests in `src/components/__tests__/` (17 test files)

**State Management**:
- Auth contexts use factory pattern for role-specific implementations
- Hooks in `src/hooks/` (9 custom hooks) for business logic
- API utilities in `src/utils/api.ts` with centralized config

### Points System

The points economy is central to the platform's operation:

- **User Points**: Earned through registration (+100), daily check-in (+10), referrals (+50/+200)
- **Lawyer Points**: Starting balance (+1000), used to unlock case details (50% of case points)
- **Consumption**: AI analysis costs based on token usage, viewing case details costs points

Points transactions are tracked in `point_models.py` with full audit trail.

### AI Integration

The platform integrates multiple AI providers:

- **OpenAI GPT models**: Primary case analysis and verdict prediction
- **Google Gemini**: Embedding service for vector similarity (configured separately)
- Prompts managed in `backend/app/services/ai_service.py`
- Embeddings use pgvector extension in PostgreSQL

### Authentication & Security

- JWT tokens with python-jose for user/lawyer/admin sessions
- Argon2 password hashing via argon2-cffi
- Email verification with 6-digit codes
- Google CAPTCHA for signup/critical actions
- IP-based rate limiting (implementation in services layer)
- CORS configured via `CORS_ORIGINS` environment variable

## Key Configuration

### Backend Environment Variables

Required in `backend/.env`:
- `DATABASE_URL`: PostgreSQL async connection string
- `SECRET_KEY`: JWT signing key
- `OPENAI_API_KEY`: Primary AI provider
- `GEMINI_API_KEY`: Embedding service (separate from OpenAI)
- `SMTP_*`: Email service configuration
- `CAPTCHA_SECRET_KEY`: Google CAPTCHA validation
- `CORS_ORIGINS`: Comma-separated allowed origins

### Frontend Environment Variables

- `VITE_API_BASE_URL`: Backend API URL (defaults to `http://127.0.0.1:8000`)

## Testing Strategy

**Backend** (34 test files in `backend/tests/`):
- Uses pytest with async support (pytest-asyncio)
- SQLite for test database (aiosqlite)
- Hypothesis for property-based testing

**Frontend** (17 test files):
- Vitest as test runner
- @testing-library/react for component testing
- Coverage via @vitest/coverage-v8

## Database Migrations

Always create migrations after model changes:

```bash
cd backend
alembic revision --autogenerate -m "Add new field to User model"
# Review the generated migration in backend/alembic/versions/
alembic upgrade head
```

## Package Management

- **Backend**: Uses `uv` (modern Python package manager) - NOT pip
- **Frontend**: Uses npm
- Always use `uv sync` instead of `pip install` for backend dependencies
