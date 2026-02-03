# GEMINI.md

This project is an **AI Legal Assistant (AI 法律咨询助手)**, a full-stack platform designed to bridge the gap between users and legal professionals using AI-driven analysis and a points-based incentive system.

## Project Overview

The system provides three distinct interfaces:
- **User Portal**: A 4-step guided process (Problem Description, Evidence Submission, Case Analysis, Lawyer Recommendation) powered by AI.
- **Lawyer Portal**: A dashboard for legal professionals to browse case leads and manage their profiles.
- **Admin Dashboard**: A management interface for system-wide monitoring, user management, and configuration.

### Core Technologies
- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Radix UI, Recharts.
- **Backend**: Python 3.13, FastAPI, PostgreSQL, SQLAlchemy (Async), Alembic.
- **AI Integration**: OpenAI SDK (compatible with GPT-4o).
- **Security**: JWT Authentication, Email Verification, IP Rate Limiting, Google CAPTCHA.

---

## Building and Running

### Backend (Python/FastAPI)
1. **Navigate to backend**: `cd backend`
2. **Environment Setup**: 
   - `cp .env.example .env` (Update `DATABASE_URL`, `SECRET_KEY`, `OPENAI_API_KEY`, etc.)
   - `uv sync` (Installs dependencies and sets up virtual environment)
3. **Database Migrations**: `alembic upgrade head`
4. **Run Server**: `uvicorn app.main:app --reload --port 8000`
5. **Testing**: `uv run pytest`

### Frontend (React/Vite)
1. **Install Dependencies**: `npm install`
2. **Run Development Server**: `npm run dev` (Runs on `http://localhost:5173` or `3000` by default)
3. **Build**: `npm run build`
4. **Testing**: `npm run test` (via Vitest)

---

## Architecture & Conventions

### Directory Structure
- `/backend`: Python FastAPI application.
    - `app/api/`: REST API endpoints (Auth, Cases, Lawyer, Admin, etc.).
    - `app/services/`: Core business logic (AI Analysis, Points, Email, Rate Limiting).
    - `app/models.py`: SQLAlchemy models for core entities.
    - `app/point_models.py`: Models specific to the points/monetization system.
- `/src`: React frontend source.
    - `components/`: UI and business components (grouped by feature).
    - `contexts/`: Authentication contexts for User, Lawyer, and Admin roles.
    - `hooks/`: Custom hooks for API interaction (`useCases`, `usePoints`).
    - `utils/`: API configuration and helper functions.

### Key Conventions
- **Routing**: The frontend uses URL hashes (`#lawyer`, `#admin`) to toggle between different role-specific interfaces within a single React app.
- **API Mapping**: The frontend maps backend `snake_case` responses to `camelCase` and vice-versa in hooks (e.g., `useCases.tsx`).
- **Database**: Uses PostgreSQL with `JSONB` for flexible data storage (conversations, evidence lists, AI analysis).
- **Authentication**: JWT-based. Each role has its own authentication context and login/registration flow.
- **AI Service**: Located in `backend/app/services/ai_service.py`, it handles complex prompt engineering for case analysis and evidence recommendation.

---

## Development Guidelines
- **Adding Models**: Create models in `backend/app/models.py` or a related file, then run `alembic revision --autogenerate -m "description"` followed by `alembic upgrade head`.
- **API Development**: Define schemas in `backend/app/schemas.py` and routes in `backend/app/api/`. Register new routers in `backend/app/main.py`.
- **Frontend Components**: Prefer using the existing UI primitives in `src/components/ui/` (Radix-based) and follow Tailwind CSS patterns.
- **Testing**: Ensure both `pytest` (backend) and `vitest` (frontend) pass before major changes.
