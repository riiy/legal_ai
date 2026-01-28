# Project: AI Legal Assistant (AI Legal APP)

## Project Overview
This project is an AI-powered legal consultation platform designed to connect users with professional lawyers and provide intelligent case analysis. It features a comprehensive points-based incentive system for both users and lawyers.

**Key Features:**
*   **User Side:** AI case analysis, lawyer recommendations, evidence submission, and points tracking.
*   **Lawyer Side:** Case marketplace (leads), detailed case viewing (via points), and professional verification.
*   **Admin Side:** Platform data dashboard and user/lawyer management.
*   **Core System:** Points economy (earning/spending) and AI integration (OpenAI) for legal insights.

**Architecture:**
*   **Frontend:** Single Page Application (SPA) built with React 18, Vite, and TypeScript.
*   **Backend:** REST API built with Python FastAPI, using PostgreSQL as the database.
*   **Documentation:** Extensive product and technical documentation is located in the `conductor/` directory.

## Tech Stack
*   **Frontend:** React 18, Vite, TypeScript, Tailwind CSS, Radix UI / Shadcn/UI, Lucide React, Recharts.
*   **Backend:** Python 3.13+, FastAPI, PostgreSQL (Asyncpg + SQLAlchemy), Alembic (Migrations), OpenAI SDK.
*   **Tools:** `uv` (Python package manager), `npm` (Node package manager).

## Building and Running

### Backend
The backend is located in the `backend/` directory.

1.  **Setup Environment:**
    ```bash
    cd backend
    cp .env.example .env
    # Edit .env with your configuration (DB URL, OpenAI Key, etc.)
    ```

2.  **Install Dependencies (using `uv`):**
    ```bash
    uv sync
    ```

3.  **Run Database Migrations:**
    ```bash
    alembic upgrade head
    ```

4.  **Start Server:**
    ```bash
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
    ```

### Frontend
The frontend source code is in the `src/` directory, with configuration files in the root.

1.  **Install Dependencies:**
    ```bash
    npm install
    ```

2.  **Start Development Server:**
    ```bash
    npm run dev
    ```
    Access the app at `http://localhost:3000` (or the port specified by Vite).

## Development Conventions

*   **File Structure:**
    *   `src/`: Frontend source (Components, Hooks, Contexts).
    *   `backend/app/`: Backend application logic (API, Models, Schemas, Services).
    *   `conductor/`: Product and technical documentation (Tracks, Specs, Plans).
*   **Styling:** Use Tailwind CSS for utility-first styling. UI components are built with Shadcn/UI (based on Radix UI).
*   **Database:** Use SQLAlchemy for ORM interactions and Alembic for schema migrations. All database operations should be asynchronous.
*   **Type Safety:** Strict TypeScript for frontend; Pydantic models for backend data validation.
