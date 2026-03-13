# GEMINI.md - AI Legal Assistant (AI 法律咨询助手)

This file provides instructional context for Gemini CLI when working on the AI Legal Assistant project.

## Project Overview
The AI Legal Assistant is a professional legal consultation platform that leverages AI to analyze legal cases and connect users with qualified lawyers. The system uses a points-based incentive mechanism to facilitate a high-quality legal service ecosystem.

### Core Roles
- **Users (普通用户)**: Submit case descriptions, receive AI-generated analysis reports (including success rate predictions), and get matched with lawyers.
- **Lawyers (律师)**: Browse a "case sea" (案源公海池), unlock detailed reports using points, and provide professional commentary to earn rewards.
- **Admins (管理员)**: Manage users, lawyers, cases, and system-wide settings (including points economy).

## Tech Stack
### Frontend
- **Framework**: React 18 (Vite 6, TypeScript 5.9+)
- **Styling**: Tailwind CSS 3.4, Radix UI (headless components)
- **Animation**: Framer Motion 12
- **Charts**: Recharts 2
- **Testing**: Vitest 4 + Testing Library

### Backend
- **Framework**: FastAPI (Python 3.13+)
- **Package Manager**: `uv`
- **Database**: PostgreSQL with `pgvector` extension
- **ORM**: SQLAlchemy 2.0 (Async)
- **Migrations**: Alembic
- **AI Services**: OpenAI SDK (Primary Analysis), Google Gemini SDK (Embeddings/Vector Search)
- **Security**: Argon2 (Password hashing), python-jose (JWT), Google reCAPTCHA
- **Email**: aiosmtplib (Async SMTP)

## Development Commands

### Backend (Working Directory: `backend/`)
```bash
# Sync environment and dependencies
uv sync

# Database migrations
alembic upgrade head
alembic revision --autogenerate -m "description"

# Seed data
uv run python seed_settings.py
uv run python seed_lawyers.py
uv run python create_admin.py

# Run development server
uvicorn app.main:app --reload --port 8000

# Testing & Quality
uv run pytest
uv run pytest --cov=app
uv run ruff check .
uv run ruff format .
```

### Frontend (Working Directory: `.`)
```bash
# Install dependencies
npm install

# Run development server (port 5173)
npm run dev

# Build & Test
npm run build
npm run test
npm run lint
npm run format
```

## Architecture & Project Structure

### Backend Layout (`backend/app/`)
- `core/`: Constants, enums (Roles, CaseStatus), custom exceptions, and business rules (points economy).
- `api/`: Modular routers for auth, cases, points, lawyer profiles, admin dashboard, etc.
- `services/`: Business logic layer.
    - `points/`: Encapsulated points transaction and calculation logic.
    - `ai_service.py`: Integration with OpenAI/Gemini for analysis.
- `models/`: SQLAlchemy async models (organized by domain).
- `schemas/`: Pydantic V2 schemas for request/response validation.

### Frontend Layout (`src/`)
- `components/`: Business logic components.
- `components/ui/`: Reusable Radix UI wrappers (shadcn/ui style).
- `contexts/`: Auth contexts using a factory pattern for User/Lawyer/Admin.
- `hooks/`: Custom hooks for data fetching and common logic.
- `features/`: Feature-specific slices (if applicable).

## Development Conventions

- **Python Standards**: Use `uv` for all package operations. Linting and formatting are enforced by **Ruff**. All new models must have corresponding type annotations.
- **Async First**: The backend is strictly asynchronous. Always use `AsyncSession` and `await` for I/O operations.
- **Frontend Standards**: Strictly use TypeScript. UI components should follow the Radix UI patterns for accessibility.
- **Points Economy**: Modifications to point logic must be validated against `backend/app/core/business_rules.py` and tested for concurrency integrity.
- **Git Hooks**: Husky is configured to run linting/formatting on both Frontend and Backend before commits.
- **Security**: Never log sensitive data. All API endpoints requiring authentication must use the appropriate dependency from `app.core.security`.
