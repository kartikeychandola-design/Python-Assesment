# Support Ticket Management System

An incrementally developed support ticket application using FastAPI, SQLAlchemy 2.x,
PostgreSQL, React, and TypeScript.

## Backend foundation

The current backend foundation provides:

- environment-based, validated configuration
- centralized logging
- a lazily initialized SQLAlchemy engine and request-scoped sessions
- API liveness and database-readiness endpoints
- ticket REST endpoints with a stable `{ error: { code, message, details } }` envelope
- pinned runtime and development dependencies

Schema migrations and seed execution will be added in later increments. The application
does not create database tables automatically.

### Prerequisites

- Python 3.12+
- PostgreSQL
- Node.js 22+

### Local setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "./backend[dev]"
cp .env.example .env
```

Update `DATABASE_URL` in `.env` to reference an existing local PostgreSQL database and
non-production credentials.

### Configuration

Configuration has one typed definition in `backend/app/core/config.py`. Values use the
following precedence:

1. Settings passed explicitly by tests or application composition
2. Process environment variables
3. Local `.env` values
4. Safe code defaults for non-sensitive settings

`DATABASE_URL` has no code default and must be supplied. The local `.env` file is ignored by
Git; deployment environments should inject values through their configuration or secret
management service instead of shipping an environment file. Settings are validated once,
cached, and immutable for the lifetime of the process. Sensitive database connection details
are masked in settings representations and must not be logged.

### Run the API

```bash
cd backend
uvicorn app.main:app --reload
```

The API documentation is available at `http://127.0.0.1:8000/docs`.

Health endpoints:

- `GET /api/v1/health` checks whether the process is running.
- `GET /api/v1/health/ready` checks whether PostgreSQL is reachable.

### Validate the foundation

From `backend/` with the virtual environment active:

```bash
ruff check .
ruff format --check .
pytest
```

Lifecycle integration tests under `tests/integration/` require a reachable PostgreSQL
database matching `DATABASE_URL` (see `.env.example`). They create and reset schema
tables for the test run and verify valid transitions persist while invalid ones return
`409` without changing stored status.

## Frontend

The frontend currently includes the ticket list and detail pages. List supports
filters, loading/error states, and offset pagination. Detail supports field updates
and lifecycle transitions through reusable feature components. Vite proxies `/api`
to the local FastAPI server during development.

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

Validate with:

```bash
npm run build
npm run lint
```
