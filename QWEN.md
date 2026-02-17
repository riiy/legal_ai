# QWEN.md - AI Legal Assistant Project Context

## Project Overview

This is an **AI-powered legal consultation platform** (AI 法律咨询助手) that connects users with lawyers through AI-driven case analysis. The system features a points-based incentive mechanism and supports three distinct user roles:

- **Users (普通用户)**: Submit legal cases, receive AI analysis, get lawyer recommendations
- **Lawyers (律师)**: Browse case pool, unlock case details with points, showcase expertise
- **Admins (管理员)**: System management, user/lawyer oversight, configuration

### Key Features
- **4-Step Intelligent Triage**: Problem description → Evidence submission → AI analysis → Lawyer recommendation
- **AI Case Analysis**: Win rate prediction, legal reasoning, case summary, simulated verdict, next steps
- **Similar Case Search**: Semantic search powered by vector embeddings (pgvector)
- **Points Economy**: Registration bonuses, daily check-ins, referrals, paid unlocks
- **Multi-layer Security**: Argon2 password hashing, JWT auth, Google CAPTCHA, rate limiting

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React 18, TypeScript 5.9+ (strict), Vite 6, Tailwind CSS 3, Radix UI, Framer Motion, Recharts |
| **Backend** | Python 3.13+, FastAPI 0.128+, SQLAlchemy 2.0 (Async), PostgreSQL + pgvector, Alembic |
| **AI** | OpenAI SDK (gpt-4o), Google Gemini (embeddings) |
| **Auth** | python-jose (JWT), Argon2 (passwords), aiosmtplib (email) |
| **Testing** | Vitest 4 (frontend), pytest + hypothesis (backend) |

## Building and Running

### Backend Setup (Python FastAPI)

```bash
cd backend

# Copy and configure environment
cp .env.example .env
# Edit .env: DATABASE_URL, SECRET_KEY, OPENAI_API_KEY, SMTP_* settings

# Install dependencies (uses uv package manager)
uv sync

# Run database migrations
alembic upgrade head

# Seed initial data (optional)
uv run python seed_settings.py
uv run python seed_lawyers.py
uv run python create_admin.py

# Start development server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup (React + Vite)

```bash
# In project root
npm install

# Start development server (runs on port 3000)
npm run dev

# Build for production
npm run build
```

### Development Commands

| Task | Command |
|------|---------|
| **Backend Test** | `cd backend && uv run pytest` |
| **Backend Lint** | `uv run ruff check . && uv run ruff format .` |
| **Frontend Test** | `npm run test` |
| **Frontend Lint** | `npm run lint` |
| **Frontend Format** | `npm run format` |
| **DB Migration** | `alembic revision --autogenerate -m "msg"` |

## Project Structure

```
Ai/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── core/               # Core infrastructure
│   │   │   ├── enums.py        # UserRole, CaseStatus, PointTransactionType
│   │   │   ├── exceptions.py   # AppException hierarchy
│   │   │   ├── messages.py     # Centralized error messages (Chinese)
│   │   │   ├── business_rules.py # Points economy constants
│   │   │   ├── security.py     # JWT, Argon2, auth dependencies
│   │   │   └── prompts/        # YAML prompt templates + registry.json
│   │   ├── services/           # Business logic layer
│   │   │   ├── ai_service.py   # AI analysis (OpenAI/Gemini)
│   │   │   ├── auth_service.py # Unified registration/login
│   │   │   ├── points/         # Points system (transactions, validation)
│   │   │   ├── email_service.py # Async email sending
│   │   │   └── ...
│   │   ├── api/                # API routes (13 modules)
│   │   │   ├── auth.py         # User authentication
│   │   │   ├── cases.py        # Case CRUD & AI analysis
│   │   │   ├── admin/          # Admin dashboard APIs
│   │   │   ├── lawyer.py       # Lawyer certification
│   │   │   └── ...
│   │   ├── models/             # SQLAlchemy models (domain-organized)
│   │   ├── schemas/            # Pydantic schemas
│   │   └── database.py         # Async PostgreSQL connection
│   ├── alembic/                # Database migrations
│   └── tests/                  # Backend tests (pytest)
│
├── src/                        # React frontend
│   ├── components/
│   │   ├── ui/                 # Radix UI wrappers (shadcn style)
│   │   ├── *Dashboard.tsx      # Role-specific dashboards
│   │   └── *AuthPage.tsx       # Role-specific auth pages
│   ├── contexts/               # Auth contexts (factory pattern)
│   ├── hooks/                  # Business logic hooks
│   ├── features/               # Feature modules
│   └── utils/                  # API config & utilities
│
├── deploy/                     # Ansible deployment configs
└── scripts/                    # Utility scripts
```

## Development Conventions

### Code Style
- **TypeScript**: Strict mode enabled (`tsconfig.json`). No unused locals/parameters.
- **Python**: Ruff for linting/formatting. Line length 120. Configured in `pyproject.toml`.
- **Pre-commit Hooks**: Auto-run on staged files (trailing whitespace, ruff, frontend lint).

### Testing Practices
- **Backend**: pytest + pytest-asyncio for async tests. Uses aiosqlite for isolated DB tests. Hypothesis for property-based testing.
- **Frontend**: Vitest + @testing-library/react. JSDOM environment.

### Prompt Engineering (YAML Assets)
The project uses an industrial-grade prompt management system:
- **Location**: `backend/app/core/prompts/`
- **Format**: YAML files with Jinja2 templates
- **Registry**: `registry.json` tracks versions and metrics
- **Workflow**: Never edit in-place. Create new version → Update `ai_service.py` route → Sync registry → Run tests

### Points System Rules
| Scenario | User Points | Lawyer Points |
|----------|-------------|---------------|
| Registration | +100 | +1000 |
| Daily Check-in | +10 | +10 |
| Referral (user) | +50 | +50 |
| Referral (lawyer) | +200 | +200 |
| AI Analysis | -ceil(tokens/1000) | - |
| Unlock Case Detail | - | -50% of case value |

See `points-service.md` for complete rules.

## Key Configuration Files

| File | Purpose |
|------|---------|
| `backend/.env` | Database, JWT secret, AI keys, SMTP settings |
| `.env.example` | Frontend environment template |
| `tsconfig.json` | TypeScript strict mode configuration |
| `pyproject.toml` | Python dependencies and Ruff/Mypy config |
| `vite.config.ts` | Vite build config with API proxy to :8000 |
| `.pre-commit-config.yaml` | Git hooks for auto-linting |

## API Endpoints Overview

| Prefix | Purpose |
|--------|---------|
| `/api/auth/*` | User authentication (register/login/verify) |
| `/api/cases/*` | Case CRUD and AI analysis |
| `/api/lawyer/*` | Lawyer certification and profile |
| `/api/admin/*` | Admin dashboard (users, lawyers, stats) |
| `/api/points/*` | Points transactions and balance |
| `/api/legal-cases/*` | Similar case search |

## Important Notes

1. **Package Managers**: Backend uses `uv` (not pip). Frontend uses `npm`.
2. **Database**: Async PostgreSQL with asyncpg. Pool size: 10, max overflow: 20.
3. **Multi-Role Auth**: Separate auth flows for Users, Lawyers, and Admins.
4. **AI Providers**: Supports both OpenAI and Gemini. Configurable via `AI_PROVIDER` env var.
5. **Email Verification**: Mandatory 6-digit code verification for registration.
6. **Rate Limiting**: IP-level rate limiting implemented in `rate_limit_service.py`.
