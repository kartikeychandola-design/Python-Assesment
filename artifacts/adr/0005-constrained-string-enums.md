# ADR 0005: Constrained string enums instead of PostgreSQL native enums

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/app/domain/enums.py`, `backend/app/models/ticket.py`, `backend/app/models/user.py`

## Context

Ticket status, priority, and user role are closed sets of values. PostgreSQL
supports native `ENUM` types, but changing them (add/rename/remove value) is a
notorious migration pain. SQLAlchemy can also persist enums as constrained strings.

## Decision

Store enums as **non-native** SQLAlchemy `Enum(..., native_enum=False,
create_constraint=True)` backed by application `StrEnum` values
(`open`, `in_progress`, etc.).

PostgreSQL sees `VARCHAR`/`TEXT` plus a CHECK constraint, not a PG enum type.
Python remains the source of allowed labels.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| PostgreSQL native enums | Strong DB-level typing | Painful alter-enum migrations; tooling friction across environments |
| Unconstrained free strings | Maximum flexibility | Invalid statuses can land in the DB; weak integrity |
| Integer / ordinal codes | Compact storage | Opaque in SQL and exports; worse DX |

## Consequences

### Benefits

- Adding a new status/priority is an application + CHECK migration, not an enum
  rewrite ritual.
- Values stay human-readable in raw SQL and CSV exports.
- Same labels flow through API, DB, and UI without mapping tables.

### Trade-offs / costs

- Slightly weaker “type identity” in the database catalog than native enums.
- CHECK constraints must be kept in sync with Python enums during migrations
  (once Alembic exists).
- Typos in raw SQL inserts are only caught by CHECK, not by a PG enum type error.

### Follow-ups

- When Alembic is introduced, generate CHECK updates alongside enum code changes.
