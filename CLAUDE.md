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

**API Layer** (`backend/app/api/`):
- 14+ router modules organized by domain (auth, cases, lawyer, admin, points, etc.)
- All routers are registered in `app/main.py` with `/api` prefix

**Services Layer** (`backend/app/services/`):
- Business logic separated from API routes
- Key services:
  - `ai_service.py`: AI case analysis using OpenAI and Google Gemini APIs
  - `point_service.py`: Points economy system managing credits across user types
  - `email_service.py`: Async email sending with retry mechanism
  - `captcha_service.py`: Google CAPTCHA verification
  - `verification_service.py`: Email verification code generation and validation

**Database Layer**:
- Async SQLAlchemy 2.0 with PostgreSQL
- Models split across `models.py` (core entities) and `point_models.py` (points system)
- `database.py` manages async session configuration
- Alembic for migrations in `backend/alembic/`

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
