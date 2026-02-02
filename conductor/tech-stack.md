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
- **Drag-and-Drop**: dnd-kit
- **Data Visualization**: Recharts
- **Icons**: Lucide React
- **Notifications**: Sonner
- **Testing**: Vitest + React Testing Library + JSDom

## Backend Stack
- **Framework**: Python FastAPI
- **Language**: Python 3.13+
- **Database**: 
  - PostgreSQL
  - SQLAlchemy (Async ORM) with **JSONB support**
  - Asyncpg (Driver)
- **Migrations**: Alembic
- **AI Integration**: OpenAI SDK (compatible with GPT-4 and other models)
- **Authentication**: 
  - Python-jose (JWT)
  - Passlib with Argon2 (Password hashing)
- **Validation**: Pydantic v2
- **Package Management**: UV
- **Mail Service**: aiosmtplib (Asynchronous SMTP)

## Infrastructure & Deployment

* **Deployment**: Ansible (Automated Playbooks)

* **Environment Management**: Python-dotenv / Pydantic-settings

* **Server Management**: Systemd (FastAPI service), Nginx (Reverse Proxy & Static Hosting)

* **Security**: 

  - IP-based rate limiting

  - CAPTCHA validation

  - Email verification codes

  - UFW (Firewall configuration)
