# Tech Stack

## Frontend Stack
- **Framework**: React 18 (Vite)
- **Language**: TypeScript
- **Styling**: 
  - Tailwind CSS
  - `tailwindcss-animate` (for Radix/Shadcn animations)
- **UI Components**: 
  - Radix UI
  - Shadcn/UI (Button, Card, Sheet, Tabs, etc.)
- **Data Visualization**: Recharts
- **Icons**: Lucide React
- **Notifications**: Sonner
- **Testing**: Vitest + React Testing Library + JSDom

## Backend Stack
- **Framework**: Python FastAPI
- **Language**: Python 3.13+
- **Database**: 
  - PostgreSQL
  - SQLAlchemy (Async ORM)
  - Asyncpg (Driver)
- **Migrations**: Alembic
- **AI Integration**: OpenAI SDK (compatible with GPT-4 and other models)
- **Authentication**: 
  - Python-jose (JWT)
  - Passlib with Argon2 (Password hashing)
- **Validation**: Pydantic v2
- **Package Management**: UV
- **Mail Service**: aiosmtplib (Asynchronous SMTP)

## Infrastructure & Tools
- **Environment Management**: Python-dotenv / Pydantic-settings
- **Security**: 
  - IP-based rate limiting
  - CAPTCHA validation
  - Email verification codes