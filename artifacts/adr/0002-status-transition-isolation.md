# ADR 0002: Status transitions isolated from field updates

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/app/domain/transitions.py`, `backend/app/services/ticket.py`, `POST /api/v1/tickets/{id}/status`, `GET /api/v1/tickets/{id}/allowed-transitions`

## Context

Ticket lifecycle is the product’s signature rule:

```text
open → in_progress → resolved → closed
open | in_progress → cancelled
```

Invalid moves must fail clearly on the backend and surface in the UI. If `status`
were just another PATCH field, clients could silently bypass the machine, and
partial updates would mix “edit title” with “close ticket” in one request.

## Decision

1. Encode allowed transitions in a pure **`TicketStatusMachine`** (no HTTP, no DB).
2. Expose lifecycle changes only via **`POST /tickets/{id}/status`**.
3. Keep **`PATCH /tickets/{id}`** limited to mutable fields (title, description,
   priority, assignee)—never status.
4. Offer **`GET /tickets/{id}/allowed-transitions`** so the UI can render only legal
   next steps without re-implementing the map.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| Status as a PATCH field with service-side validation | Fewer endpoints | Easy for clients to treat status like any string field; mixes edit and lifecycle semantics |
| Workflow engine / BPM library | Explicit graph tooling | Heavy dependency for five states; harder to explain in assessment artifacts |
| DB trigger / CHECK-only enforcement | Centralized in Postgres | Awkward for “allowed next states” messaging; duplicates policy away from tests/UI helpers |
| Frontend-only gating | Better UX quickly | Does not satisfy mandatory backend rejection + integration proof |

## Consequences

### Benefits

- Invalid transitions map to a stable conflict error (`invalid_status_transition`)
  with `current_status`, `requested_status`, and `allowed_statuses`.
- The transition map is the single source of truth for unit and integration tests.
- UI buttons can be driven by the server helper endpoint.

### Trade-offs / costs

- Clients must learn two update paths (PATCH vs status POST).
- Allowed-transitions currently requires an extra round trip (and may re-fetch the
  ticket in the service)—acceptable for MVP clarity over micro-optimization.
- Terminal states (`closed`, `cancelled`) are hard stops; reopening would need a
  deliberate new ADR.

### Follow-ups

- Keep integration tests covering the full invalid matrix against PostgreSQL
  (see ADR 0011).
