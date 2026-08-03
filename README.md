# Support Ticket Management System

Internal support ticket application for creating, assigning, searching, commenting on,
and progressing tickets through an enforced lifecycle.

**Stack:** FastAPI · SQLAlchemy 2.x · PostgreSQL · React · TypeScript

**Current scope (Core MVP):** ticket API (create, list/filter/search, detail, update,
status transitions), React list + detail UI, domain status machine, and PostgreSQL-backed
lifecycle integration tests.

**Not in scope yet:** real authentication, Alembic migrations/seed package, comments UI,
CSV export UI, ticket create page.

---

## Quick start

From a clean clone:

```bash
# 1) Backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "./backend[dev]"
cp .env.example .env
# Edit DATABASE_URL in .env to match your local Postgres

# 2) Database (example)
createdb ticket_app   # or create via psql
# Bootstrap schema from ORM metadata (temporary until Alembic lands)
cd backend
python - <<'PY'
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import get_engine
import app.models  # noqa: F401

get_settings.cache_clear()
Base.metadata.create_all(bind=get_engine())
print("Schema created")
PY
cd ..

# 3) API
cd backend
uvicorn app.main:app --reload
# API: http://127.0.0.1:8000/docs

# 4) Frontend (new terminal)
cd frontend
cp .env.example .env
npm install
npm run dev
# UI: http://127.0.0.1:5173
```

Vite proxies `/api` to `http://127.0.0.1:8000` during development.

---

## Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.12+ |
| Node.js | 22+ |
| PostgreSQL | 14+ (16 recommended) |
| npm | bundled with Node |

Optional: [`uv`](https://github.com/astral-sh/uv) can sync the backend lockfile via
`uv sync --project backend --locked --extra dev`.

---

## Repository layout

```text
.
├── artifacts/
│   └── adr/                 # Architecture Decision Records (why, not just what)
├── backend/                 # FastAPI application + tests
│   ├── app/
│   │   ├── api/             # routes, deps, error mapping
│   │   ├── core/            # settings, logging
│   │   ├── db/              # engine/session
│   │   ├── domain/          # enums, status machine, errors
│   │   ├── models/          # SQLAlchemy ORM
│   │   ├── repositories/    # persistence contracts + SQLAlchemy
│   │   ├── schemas/         # Pydantic request/response DTOs
│   │   └── services/        # business use cases
│   └── tests/               # unit + integration
├── frontend/                # React + TypeScript UI
│   └── src/
│       ├── api/             # HTTP client
│       ├── features/        # ticket list/detail
│       ├── components/      # shared UI
│       └── routes/          # lightweight History API router
├── .env.example             # backend environment template
└── README.md
```

---

## Backend setup

### Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "./backend[dev]"
cp .env.example .env
```

### Configure PostgreSQL

Update `.env`:

```env
DATABASE_URL=postgresql+psycopg://ticket_app:change-me@localhost:5432/ticket_app
```

Create a dedicated database and user for local work. Do not commit real credentials.

### Schema bootstrap (temporary)

Alembic migrations are not in the repo yet. For local development, create tables from ORM
metadata (see Quick start). Integration tests also create/drop schema against the test
database automatically.

### Run the API

```bash
cd backend
uvicorn app.main:app --reload
```

| URL | Purpose |
|-----|---------|
| http://127.0.0.1:8000/docs | OpenAPI UI (source of truth for payloads) |
| http://127.0.0.1:8000/api/v1/health | Process liveness |
| http://127.0.0.1:8000/api/v1/health/ready | Database readiness |

### Seed a user for create flows

Ticket creation requires an existing active user and `X-Acting-User-Id`.

Example (from `backend/` with venv active):

```bash
python - <<'PY'
import uuid
from app.db.session import get_session_factory
from app.domain.enums import UserRole
from app.models import User

session = get_session_factory()()
user = User(
    id=uuid.uuid4(),
    name="Local Agent",
    email="agent@example.com",
    role=UserRole.AGENT,
    is_active=True,
)
session.add(user)
session.commit()
print(user.id)
session.close()
PY
```

Use the printed UUID as `X-Acting-User-Id` when calling `POST /api/v1/tickets`.

---

## Frontend setup

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open http://127.0.0.1:5173.

| Screen | Route | Notes |
|--------|-------|-------|
| Ticket list | `/tickets` | Filters, search, offset pagination |
| Ticket detail | `/tickets/:id` | Edit fields + lifecycle transitions |

`VITE_API_BASE_URL` defaults to `/api/v1` and is proxied to the backend in dev.

---

## Configuration reference

Settings live in `backend/app/core/config.py`.

**Precedence**

1. Explicit settings passed in tests / app factory  
2. Process environment variables  
3. Local `.env`  
4. Safe code defaults (non-secret values only)

| Variable | Required | Purpose |
|----------|----------|---------|
| `DATABASE_URL` | yes | PostgreSQL SQLAlchemy URL (`postgresql+psycopg://...`) |
| `APP_NAME` | no | API title |
| `APP_ENV` | no | `development` \| `test` \| `production` |
| `LOG_LEVEL` | no | Logging level |
| `DB_POOL_SIZE` | no | SQLAlchemy pool size |
| `DB_MAX_OVERFLOW` | no | Pool overflow |
| `DB_POOL_TIMEOUT_SECONDS` | no | Pool checkout timeout |
| `DB_POOL_RECYCLE_SECONDS` | no | Connection recycle period |
| `VITE_API_BASE_URL` | no | Frontend API base path |

Never commit `.env`. `DATABASE_URL` is treated as a secret and masked in settings representations.

---

## Architecture (contributor map)

```text
React UI
  → HTTP / JSON
FastAPI routes + Pydantic schemas
  → TicketService (use cases)
  → repositories / unit of work
  → PostgreSQL
```

For the **reasoning and trade-offs** behind these choices (layering, status
isolation, acting-user header, error envelope, enums, UUIDs/versioning, testing,
and deferred Alembic/auth), see [`artifacts/adr/`](artifacts/adr/README.md).

Rules of thumb:

- **Controllers stay thin** — validate transport shape, call services, return DTOs.
- **Business rules live in services / domain** — especially the status state machine.
- **Status is not a PATCH field** — use `POST /api/v1/tickets/{id}/status`.
- **Errors use a stable envelope:**

```json
{
  "error": {
    "code": "invalid_status_transition",
    "message": "Cannot transition ticket from open to closed",
    "details": {
      "current_status": "open",
      "requested_status": "closed",
      "allowed_statuses": ["cancelled", "in_progress"]
    }
  }
}
```

### Allowed status transitions

```text
open        → in_progress, cancelled
in_progress → resolved, cancelled
resolved    → closed
closed      → (none)
cancelled   → (none)
```

---

## API conventions

Base path: `/api/v1`

| Method | Path | Notes |
|--------|------|-------|
| `POST` | `/tickets` | Requires `X-Acting-User-Id` (MVP identity) |
| `GET` | `/tickets` | Filters: `status`, `priority`, `assigned_to_id`, `created_by_id`, `q`, `limit`, `offset` |
| `GET` | `/tickets/{id}` | Detail |
| `PATCH` | `/tickets/{id}` | Title/description/priority/assignee only; omit ≠ `null` |
| `POST` | `/tickets/{id}/status` | Lifecycle transition |
| `GET` | `/tickets/{id}/allowed-transitions` | UI next-step helper |

`X-Acting-User-Id` is **not authentication**. It is a temporary MVP header for create/export-style
flows until real auth is added. Do not treat it as production identity.

OpenAPI at `/docs` is the payload source of truth.

---

## Testing

### Backend

From `backend/` with the virtual environment active and `DATABASE_URL` pointing at a
**dedicated test database** (recommended name contains `_test`):

```bash
ruff check .
ruff format --check .
pytest
```

- Unit tests cover domain, services, API contracts, and models.
- Integration tests under `tests/integration/` require PostgreSQL. They create/reset tables
  and verify:
  - valid transitions persist
  - invalid transitions return `409` and leave status unchanged

Example test DB URL:

```env
DATABASE_URL=postgresql+psycopg://ticket_app:test-only@localhost:5432/ticket_app_test
```

### Frontend

```bash
cd frontend
npm run build
npm run lint
```

---

## Development workflow

1. Branch from `main` using a descriptive name (for example `cursor/<topic>-72b7`).
2. Keep changes focused; prefer small, reviewable commits.
3. Put business rules in `services/` / `domain/`, not in routes or React components.
4. Keep status transitions behind the status machine and dedicated endpoint.
5. Update or add tests with behavior changes — especially lifecycle rules.
6. Never commit secrets, `.env`, or production credentials.
7. Do not push directly to `main`.

### Where to add common work

| Change | Start here |
|--------|------------|
| Lifecycle rules | `backend/app/domain/transitions.py` |
| Ticket use cases | `backend/app/services/ticket.py` |
| HTTP endpoints | `backend/app/api/routes/` + `schemas/` |
| Queries / persistence | `backend/app/repositories/` |
| List/detail UI | `frontend/src/features/tickets/` |
| Shared HTTP client / errors | `frontend/src/api/client.ts` |

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `/health/ready` returns 503 | Postgres down or bad `DATABASE_URL` | Check DB process, credentials, database name |
| `pytest` integration failures | No Postgres / wrong DB | Create `ticket_app_test`, grant privileges, set `DATABASE_URL` |
| Frontend API calls fail | API not running or proxy bypassed | Start uvicorn; keep `VITE_API_BASE_URL=/api/v1` in dev |
| `POST /tickets` → 422 `user_unavailable` | Acting user missing/inactive | Seed an active user and send its UUID header |
| `POST .../status` → 409 | Illegal transition | Call `/allowed-transitions` and only offer those statuses |
| Tables missing on API start | Schema not bootstrapped | Run the temporary `create_all` snippet in Quick start |

---

## Known limitations

- No JWT/session authentication or RBAC enforcement yet (`UserRole` is stored, not enforced).
- No Alembic migration package or formal seed scripts yet.
- Comment model exists; comments API/UI are not implemented.
- CSV export endpoint/UI not implemented.
- Ticket create page not implemented in the UI (API create works).
- List search uses `ILIKE '%term%'` and will need indexing strategy before large datasets.
- Optimistic concurrency uses a `version` column; clients do not yet send version preconditions.

---

## Useful commands cheatsheet

```bash
# Backend
source .venv/bin/activate
cd backend
uvicorn app.main:app --reload
ruff check . && ruff format --check .
pytest

# Frontend
cd frontend
npm run dev
npm run build
npm run lint
```
