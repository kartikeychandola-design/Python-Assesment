# ADR 0011: Unit tests with fakes plus PostgreSQL lifecycle integration tests

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/tests/`, `backend/tests/integration/test_ticket_lifecycle.py`

## Context

Assessment requirements insist on **integration tests** proving:

- valid transitions persist
- invalid transitions are rejected and do not persist

Unit tests alone (mocked DB) cannot fully prove CHECK constraints, optimistic
locking, or end-to-end HTTP + Postgres behavior. Conversely, making every test an
integration test would be slow and brittle for service/edge cases.

## Decision

Use a **two-layer** strategy:

1. **Unit tests** — status machine, service with repository fakes, API routes with
   mocked services, error envelope mapping, config/models.
2. **Integration tests** — real FastAPI app + real PostgreSQL for the ticket
   lifecycle happy path, cancel paths, and the full invalid transition matrix.

Prefer a dedicated database name containing `_test`. Schema for integration runs
is created/dropped around the suite until Alembic is standard.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| SQLite for integration | Easy CI | Diverges from Postgres enums/constraints/JSON behavior we rely on |
| Only mocked API tests | Fast | Fails the “must prove persistence + rejection” bar |
| Only integration tests | High confidence | Slow feedback for pure domain/service logic |
| Testcontainers everywhere from day one | Hermetic CI | Extra infra complexity; local Postgres was sufficient for current env |

## Consequences

### Benefits

- Fast iteration on domain rules without Docker for every save.
- Lifecycle matrix is proven against the real database engine.
- Error codes asserted at HTTP boundary match UI expectations.

### Trade-offs / costs

- Contributors need a live Postgres and a disposable test DB.
- Schema bootstrap without Alembic is duplicated (local `create_all` vs test setup).
- Integration suite is environment-sensitive if `DATABASE_URL` points at a
  non-test database (operational risk—documented in README).

### Follow-ups

- Mark integration tests with `@pytest.mark.integration` for selective CI jobs.
- Align schema lifecycle with Alembic once ADR 0012 is resolved.
