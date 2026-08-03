# ADR 0001: Modular monolith with layered backend

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/app/api/`, `backend/app/services/`, `backend/app/repositories/`, `backend/app/domain/`, `backend/app/models/`

## Context

We needed a backend that is small enough for an assessment MVP, but structured so
lifecycle rules, persistence, and HTTP concerns stay testable and separable. The
signature requirement—invalid status transitions must be rejected by the backend—
made “put everything in route handlers” a poor fit.

The stack was already locked (FastAPI, SQLAlchemy 2.x, PostgreSQL), so the question
was packaging and dependency direction, not framework choice.

## Decision

Ship a **modular monolith** with a clear vertical layering:

```text
HTTP / Pydantic schemas
  → services (use cases)
  → repositories / unit of work
  → SQLAlchemy models / PostgreSQL
```

Domain policy (enums, status machine, domain exceptions) lives under `app/domain/`
and does not import FastAPI or SQLAlchemy session APIs.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| Fat controllers / “CRUD in routes” | Fastest to demo | Hard to unit-test transitions without HTTP; business rules leak into transport |
| Microservices (tickets / users / comments) | Clean ownership boundaries | Overkill for one team and one database; ops and integration cost dominate MVP |
| Hexagonal/ports-and-adapters everywhere | Strong isolation | Too much ceremony for current size; we took a lighter version via protocols |

## Consequences

### Benefits

- Controllers stay thin: validate shape, call a service, map responses.
- Status and assignment rules can be unit-tested without spinning up FastAPI.
- Persistence can be swapped in tests via repository fakes.

### Trade-offs / costs

- More files and indirection than a single-module FastAPI tutorial app.
- Cross-cutting changes (for example a new ticket field) often touch schema + model + service + API.
- Layer boundaries are convention-enforced, not a hard compiler firewall.

### Follow-ups

- Keep adding features through the same seams (comments, CSV export) rather than
  special-casing new endpoints in routes.
