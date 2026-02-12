# GEMINI.md

This project is an **AI Legal Assistant (AI 法律咨询助手)**, a full-stack platform designed to bridge the gap between users and legal professionals using AI-driven analysis and a points-based incentive system.

## Project Overview

The system provides three distinct interfaces:
- **User Portal**: A 4-step guided process (Problem Description → Evidence Submission → Case Analysis → Lawyer Recommendation) powered by AI with voice input support.
- **Lawyer Portal**: A dashboard for legal professionals to browse case leads, manage their profile, and showcase classic cases.
- **Admin Dashboard**: A management interface for system-wide monitoring, user/lawyer management, case oversight, and settings configuration.
- **Legal Case Library**: A searchable database of historical legal cases for reference and analysis.
- **Feedback System**: A mechanism for users and lawyers to provide feedback to improve the platform.

### Core Technologies
- **Frontend**: React 18, Vite 6, TypeScript (strict mode), Tailwind CSS 3, Radix UI, Recharts, Framer Motion.
- **Backend**: Python 3.13, FastAPI 0.128+, PostgreSQL, SQLAlchemy 2 (Async), Alembic, Pydantic 2.
- **AI Integration**: OpenAI SDK (compatible with GPT-4o and o1 models).
- **Security**: JWT Authentication (python-jose), Argon2 password hashing, Email Verification, IP Rate Limiting, Google CAPTCHA.
- **Testing**: Vitest (frontend), pytest + pytest-asyncio + hypothesis (backend).

---

## Building and Running

### Backend (Python/FastAPI)
1. **Navigate to backend**: `cd backend`
2. **Environment Setup**: 
   - `cp .env.example .env` (Update `DATABASE_URL`, `SECRET_KEY`, `OPENAI_API_KEY`, SMTP settings, etc.)
   - `uv sync` (Installs dependencies and sets up virtual environment)
3. **Database Migrations**: `alembic upgrade head`
4. **Seed Data** (optional): `uv run python seed_settings.py && uv run python seed_lawyers.py`
5. **Run Server**: `uvicorn app.main:app --reload --port 8000`
6. **Testing**: `uv run pytest`

### Frontend (React/Vite)
1. **Install Dependencies**: `npm install`
2. **Run Development Server**: `npm run dev` (Runs on `http://localhost:3000`)
3. **Build**: `npm run build`
4. **Testing**: `npm run test` (via Vitest)

---

## Architecture & Conventions

### Directory Structure
```
/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── api/                # REST API routers
│   │   │   ├── admin/          # Admin package (auth, stats, users, cases, lawyers)
│   │   │   ├── auth.py         # User/Lawyer authentication & registration
│   │   │   ├── cases.py        # Case CRUD & AI analysis
│   │   │   ├── points.py       # Points system operations
│   │   │   ├── lawyer.py       # Lawyer profile management
│   │   │   ├── lawyer_cases.py # Lawyer case interactions
│   │   │   ├── lawyer_classic_cases.py  # Lawyer showcase cases
│   │   │   ├── case_comments.py # Case commenting system
│   │   │   ├── leads.py        # Lawyer lead management
│   │   │   ├── settings.py     # System settings API
│   │   │   ├── legal_cases.py  # Legal case library search
│   │   │   ├── feedback.py     # User feedback system
│   │   │   ├── meta.py         # Metadata and stats
│   │   │   └── public.py       # Publicly accessible endpoints
│   │   ├── services/           # Core business logic
│   │   │   ├── ai_service.py   # OpenAI integration & prompt engineering
│   │   │   ├── point_service.py # Points economy logic
│   │   │   ├── email_service.py # Async SMTP email sending
│   │   │   ├── rate_limit_service.py # IP-based rate limiting
│   │   │   ├── captcha_service.py # Google CAPTCHA verification
│   │   │   ├── settings_service.py # Dynamic settings management
│   │   │   ├── recommendation_service.py # Lawyer matching
│   │   │   ├── lead_service.py # Lead scoring & management
│   │   │   ├── case_search_service.py # Legal case search
│   │   │   ├── feedback_service.py # Feedback management
│   │   │   ├── transaction_manager.py # Atomic transaction handling
│   │   │   ├── points_audit_logger.py # Points audit trail
│   │   │   └── error_handler.py # Centralized error handling
│   │   ├── models.py           # Core SQLAlchemy models (User, Case, Lawyer, Admin)
│   │   ├── point_models.py     # Points-specific models
│   │   ├── case_comment_models.py # Case comment models
│   │   ├── schemas.py          # Pydantic request/response schemas
│   │   └── database.py         # Async database configuration
│   ├── alembic/                # Database migrations
│   ├── tests/                  # Backend tests (34 files)
│   └── scripts/                # Utility scripts
├── src/                        # React frontend
│   ├── components/             # UI & business components (32+ files)
│   │   ├── ui/                 # Radix-based primitives (48 files)
│   │   ├── __tests__/          # Component tests (17 files)
│   │   ├── *Dashboard.tsx      # Role-specific dashboards
│   │   ├── *AuthPage.tsx       # Role-specific auth pages
│   │   └── ...                 # Feature components
│   ├── hooks/                  # Custom React hooks
│   │   ├── useCases.tsx        # Case management
│   │   ├── usePoints.ts        # Points operations
│   │   ├── useCaseComments.ts  # Comment system
│   │   ├── useLawyerCases.ts   # Lawyer case interactions
│   │   ├── useVoiceInput.ts    # Voice input handling
│   │   ├── useAdmin*.ts        # Admin-specific hooks
│   │   └── useSimilarCases.ts  # Legal case library search
│   ├── contexts/               # Auth contexts (factory pattern)
│   │   ├── auth/               # Shared auth factory
│   │   ├── AuthContext.tsx     # User auth
│   │   ├── LawyerAuthContext.tsx # Lawyer auth
│   │   └── AdminAuthContext.tsx # Admin auth
│   └── utils/                  # API config & helpers
├── deploy/                     # Ansible deployment (roles, playbooks)
└── tests/                      # Frontend integration tests
```

### Key Conventions
- **Routing**: The frontend uses standard path-based routing (`/lawyer`, `/admin`) via `react-router-dom`'s `BrowserRouter` within a single React app.
- **API Mapping**: Frontend hooks map backend `snake_case` responses to `camelCase` and vice-versa.
- **Database**: Uses PostgreSQL with `JSONB` for flexible storage (conversations, evidence lists, AI analysis results).
- **Authentication**: JWT-based with role-specific contexts using a factory pattern (`createAuthContext`).
- **AI Service**: `backend/app/services/ai_service.py` handles prompt engineering for case analysis, evidence recommendation, and legal syllogism.
- **Points System**: Comprehensive economy model documented in `points_system.md`. Users earn points for registration/referrals, lawyers spend points to access case details.

---

## Development Guidelines

### Adding Database Models
1. Create models in `backend/app/models.py` (or appropriate `*_models.py` file)
2. Run `alembic revision --autogenerate -m "description"`
3. Run `alembic upgrade head`

### API Development
1. Define Pydantic schemas in `backend/app/schemas.py` (or `*_schemas.py`)
2. Create routes in `backend/app/api/`
3. Register new routers in `backend/app/main.py`

### Frontend Components
- Use existing UI primitives in `src/components/ui/` (Radix-based)
- Follow Tailwind CSS patterns established in the codebase
- Create hooks in `src/hooks/` for API interaction logic

### Testing
- **Backend**: `uv run pytest` (unit, integration, property-based with hypothesis)
- **Frontend**: `npm run test` (Vitest with React Testing Library)
- Ensure both pass before major changes

### Code Style
- TypeScript strict mode is enabled
- Pydantic uses `ConfigDict` (not deprecated `Config` class)
- Auth contexts use factory pattern for DRY code
