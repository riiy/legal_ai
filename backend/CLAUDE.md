# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Legal Assistant Backend — FastAPI + SQLAlchemy + AsyncPG service powering a legal consultation platform with multi-provider AI (OpenAI/Gemini), case analysis, lawyer recommendations, and points/rewards system.

## Build & Development Commands

```bash
# Install dependencies (uv package manager)
uv sync

# Install pre-commit hooks (recommended)
uv run pre-commit install

# Run the server
uv run python -m uvicorn app.main:app --reload

# Run tests
uv run pytest
uv run pytest -k test_name  # Single test
uv run pytest --cov=app      # With coverage

# Linting & Type Checking
uv run ruff check .
uv run mypy .

# Database migrations
uv run alembic revision --autogenerate -m "description"
uv run alembic upgrade head
uv run alembic downgrade -1
```

## Architecture

```
backend/
├── app/
│   ├── api/              # FastAPI routers (auth, cases, lawyer, messages, points, etc.)
│   ├── core/             # Core modules: exceptions, security, prompts (YAML-based), enums
│   ├── models/           # SQLAlchemy ORM models (User, Lawyer, Case, Point, Message, etc.)
│   ├── schemas/          # Pydantic schemas for request/response validation
│   ├── services/         # Business logic: AI, auth, cases, points, recommendations
│   │   └── recommendation/  # Scorer-based lawyer recommendation engine
│   └── utils/            # Utility modules
├── alembic/              # Database migrations
├── tests/                # Pytest tests (async, per-feature modules)
└── seeds_data/           # Seed data for development
```

### Key Components

- **API Layer**: `app/api/` — REST endpoints mounted in `app/main.py` under `/api` prefix
- **Database**: PostgreSQL with async SQLAlchemy, connection pooling, Alembic migrations
- **AI Service**: `app/services/ai_service.py` — Abstracts OpenAI/Gemini via `AI_PROVIDER` setting; uses YAML prompts from `app/core/prompts/registry.json`
- **Prompt System**: Structured YAML prompts with version tracking in `registry.json`; loaded via `PromptService`
- **Recommendation Engine**: `app/services/recommendation/` — Pipeline-based lawyer scoring with pluggable scorers
- **Points System**: Comprehensive points tracking, transactions, invitations, daily check-ins

### Data Models (`app/models/__init__.py`)

- **Users**: `User`, `Admin`, `Lawyer`
- **Cases**: `Case`, `LegalCase`, `LawyerClassicCase`
- **Points**: `UserPointAccount`, `LawyerPointAccount`, `PointTransaction`, `DailyCheckin`, `InvitationCode`
- **Messaging**: `Conversation`, `Message`
- **System**: `SystemSetting`, `Feedback`, `EmailLog`, `IPRateLimit`

## Configuration

Environment variables via `.env` (see `.env.example`):

```ini
DATABASE_URL=postgresql+asyncpg://...
SECRET_KEY=...
AI_PROVIDER=openai|gemini
OPENAI_API_KEY=...
GEMINI_API_KEY=...
SMTP_* (email service)
```

Settings defined in `app/config.py` using `pydantic-settings`.

## Testing Conventions

- Pytest with `pytest-asyncio` (auto mode, session scope)
- Test database: `ai_test` (configured in `tests/conftest.py`)
- Fixtures: `session` (AsyncSession), `client` (AsyncClient), `engine`
- Per-feature test files: `test_<feature>.py`
- Database truncated per test via `TRUNCATE ... RESTART IDENTITY CASCADE`

## Code Style

- **Ruff**: Line length 120, excludes `alembic/versions`
- **MyPy**: Strict for app code, relaxed for tests; Python 3.13 target
- **Imports**: `isort` with known-first-party `["app"]`
- **Pre-commit**: Hooks configured at project root (`../.pre-commit-config.yaml`) — runs ruff check/format, mypy, YAML/TOML validation, trailing whitespace fixes

## Git Workflow

- Conventional commits: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `ci`
- Plan complex features with planner agent before coding
- Use TDD approach for new features and bug fixes
- Run code-reviewer agent after writing code
