# Tech Stack - AI Legal Assistant (AI 法律咨询助手)

## Frontend
- **Language**: TypeScript
- **Framework**: React 18 (Vite)
- **Styling**: Tailwind CSS + Radix UI + Shadcn/UI (Responsive and accessible components)
- **State Management**: React Context / Hooks
- **Data Visualization**: Recharts (For win-rate and case analytics)
- **Icons & UI**: Lucide React + Sonner (Notifications)

## Backend
- **Language**: Python 3.13
- **Framework**: FastAPI (High-performance asynchronous API)
- **Database**: PostgreSQL (Relational storage for users, cases, and points)
- **ORM & Migrations**: SQLAlchemy (Async) + Alembic
- **AI Integration**: OpenAI SDK (Powering case analysis and evidence recommendation)
- **Authentication**: JWT (python-jose) + Argon2 (Passlib) for secure password hashing
- **Mail Service**: aiosmtplib (Asynchronous SMTP)

## Infrastructure & Tools
- **Package Management**: npm (Frontend) + uv (Backend)
- **Testing**: Vitest (Frontend) + Pytest (Backend)
- **Validation**: Pydantic (Backend data validation and settings)
