# ADR 0003: MVP identity via `X-Acting-User-Id`

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/app/api/deps.py`, ticket create route, README identity notes

## Context

Create flows (and later CSV export of self-created tickets) need a notion of
“who is acting” so `created_by_id` is real and queryable. Full authentication
(sessions/JWT/OAuth, password hashing, role enforcement) is listed as stretch and
would dominate early delivery.

## Decision

Use a temporary request header:

```http
X-Acting-User-Id: <user-uuid>
```

- Required for ticket **create** (and intended for creator-scoped export later).
- Resolved to a UUID and validated against an existing, usable user row.
- Documented explicitly as **not authentication**—spoofable by design for MVP.

Users themselves are **seeded**, not self-registered.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| Real JWT / session auth from day one | Production-shaped | Out of Core scope; blocks ticket lifecycle delivery |
| Hard-coded system user for all creates | Zero client complexity | Breaks “tickets I created” / CSV-by-creator semantics |
| Pass `created_by_id` in the JSON body | Simple | Encourages clients to impersonate creators without a named identity seam |
| Anonymous tickets | Fastest | Conflicts with assignment, filtering, and export requirements |

## Consequences

### Benefits

- Unblocks creator attribution and filtering without an auth subsystem.
- Leaves a clear upgrade path: replace header resolution with a real principal.
- Keeps OpenAPI/docs honest about the temporary contract.

### Trade-offs / costs

- Anyone who can call the API can act as any user id.
- Easy to misuse in demos if the header is forgotten or copied incorrectly.
- Authorization (who may transition/assign) is not modeled yet.

### Follow-ups

- When auth lands, supersede this ADR: map authenticated subject → acting user and
  remove or lock down the header in non-dev environments (see ADR 0012).
