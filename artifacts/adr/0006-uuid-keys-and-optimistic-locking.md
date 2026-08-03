# ADR 0006: UUID primary keys and optimistic ticket versioning

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/app/models/ticket.py` (`id`, `version`, `version_id_col`), error `concurrent_ticket_update`

## Context

Tickets, users, and comments are referenced across APIs and will appear in URLs.
We also expect concurrent edits (agent updates fields while another transition
runs). Last-write-wins without detection would hide conflicts.

## Decision

1. Use **UUID primary keys** generated in the application (`uuid4`) for User,
   Ticket, and Comment.
2. Add an integer **`version`** column on tickets with SQLAlchemy
   `version_id_col` optimistic concurrency.
3. Map `StaleDataError` to the API envelope code `concurrent_ticket_update`.

Foreign keys use `ON DELETE RESTRICT` so users referenced by tickets/comments
cannot disappear silently.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| Serial / bigserial integer IDs | Familiar, compact | Easier to enumerate; awkward for distributed/demo merges |
| ULID / time-sortable IDs | Better locality | Extra dependency/convention without clear MVP need |
| Pessimistic row locks on every write | Strong consistency | Higher contention; more complex request paths |
| No concurrency control | Simplest | Silent overwrites on concurrent PATCH/transition |

## Consequences

### Benefits

- IDs are opaque and safe in client-visible URLs.
- Concurrent updates fail loudly instead of silently clobbering.
- Restrict deletes protect historical ticket attribution.

### Trade-offs / costs

- UUIDs are larger indexes than ints; fine at assessment scale.
- Clients do not yet send `If-Match` / version explicitly—conflicts surface after
  the write attempt via SQLAlchemy’s version check.
- Restrict deletes mean user retirement needs an explicit deactivation strategy
  (not soft-delete yet).

### Follow-ups

- Optionally expose `version` for conditional updates from the UI.
