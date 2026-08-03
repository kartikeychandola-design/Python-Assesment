# ADR 0012: Defer Alembic migrations and real authentication

- **Status:** Deferred
- **Date:** 2026-08-03
- **Related code:** README limitations; local `Base.metadata.create_all`; ADR 0003

## Context

Two production-grade subsystems were deliberately postponed so Core MVP could
prove ticket lifecycle, API shape, and UI against PostgreSQL:

1. **Schema migrations** (Alembic) and a formal **seed package** for users
2. **Real authentication / authorization**

Both are valuable; neither was required to demonstrate the signature status
machine or the modular backend.

## Decision

**Defer** for now:

| Concern | Temporary approach | Intended later approach |
|---------|--------------------|-------------------------|
| Schema | ORM `create_all` for local/dev; test suite create/drop | Alembic revisions + upgrade on deploy |
| Users | Manual/SQL seed of known UUIDs | Versioned seed or admin bootstrap |
| Identity | `X-Acting-User-Id` (ADR 0003) | JWT/session auth mapping to `User` |
| Authorization | None beyond “user must exist” on create | Role-aware rules for assign/transition |

This ADR exists so deferral is an explicit decision—not an accident.

## Alternatives considered

| Option | Why considered | Why not chosen (yet) |
|--------|----------------|----------------------|
| Alembic from commit one | Clean ops story | Would delay first vertical slice; schema still evolving |
| Auth from commit one | Secure demos | Stretch scope; blocks creator flows behind login UX |
| Skip documenting deferral | Less paperwork | Reviewers cannot tell intentional MVP cuts from gaps |

## Consequences

### Benefits

- Faster path to working lifecycle API + UI + integration proof.
- Avoids rewriting migration history while models settle.
- Keeps auth design open until roles/permissions are specified.

### Trade-offs / costs

- New environments need a documented bootstrap ritual.
- Risk of schema drift between developer machines.
- API is not safe to expose publicly with the acting-user header.
- Seed users are easy to forget, causing confusing `user_unavailable` errors.

### Follow-ups

- Introduce Alembic; replace README `create_all` bootstrap.
- Add seed command for demo agents/requesters.
- Supersede ADR 0003 when real auth lands.
- Revisit DELETE RESTRICT + inactive users as part of auth/identity work.
