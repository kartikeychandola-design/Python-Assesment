# Support Ticket Management System

An incrementally developed support ticket application using FastAPI, SQLAlchemy 2.x,
PostgreSQL, React, and TypeScript.

## Backend foundation

The current backend foundation provides:

- environment-based, validated configuration
- centralized logging
- a lazily initialized SQLAlchemy engine and request-scoped sessions
- API liveness and database-readiness endpoints
- pinned runtime and development dependencies

Schema migrations and business features will be added in later increments. The application
does not create database tables automatically.

### Prerequisites

- Python 3.12+
- PostgreSQL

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
