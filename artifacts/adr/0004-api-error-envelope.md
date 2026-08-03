# ADR 0004: Stable API error envelope

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/app/api/errors.py`, frontend API client error handling

## Context

The UI must show clear failures for validation errors, missing tickets, unavailable
users, invalid transitions, and concurrent updates. FastAPI’s default validation
payload and ad-hoc `HTTPException(detail=...)` shapes are inconsistent and awkward
for a typed frontend to branch on.

## Decision

All handled API failures use one envelope:

```json
{
  "error": {
    "code": "invalid_status_transition",
    "message": "Human-readable summary",
    "details": { }
  }
}
```

- `code` is a stable machine string (for example `validation_error`,
  `ticket_not_found`, `invalid_status_transition`, `concurrent_ticket_update`).
- `message` is safe to show or log.
- `details` is optional and structured per code (field lists, allowed statuses, ids).

Domain exceptions are mapped centrally in exception handlers—not sprinkled as
raw HTTP exceptions inside services.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| FastAPI / Starlette defaults only | Zero custom code | Frontend must special-case multiple shapes |
| RFC 7807 Problem Details only | Standard | Slightly heavier; team preferred a minimal nested `error` object agreed early |
| Free-form string `detail` | Idiomatic FastAPI | Weak for typed UI branching and tests |

## Consequences

### Benefits

- Frontend can switch on `error.code` reliably.
- Tests assert stable contracts instead of brittle message text alone.
- Domain layer stays HTTP-agnostic; mapping lives at the edge.

### Trade-offs / costs

- Custom handlers must stay complete as new domain errors appear.
- OpenAPI error schemas are less automatic than success models unless maintained.
- Clients depending on FastAPI’s default validation body will break—by design.

### Follow-ups

- Extend the same envelope for comments and CSV endpoints when added.
