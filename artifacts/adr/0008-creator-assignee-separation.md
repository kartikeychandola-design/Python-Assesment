# ADR 0008: Creator and assignee as distinct ticket roles

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `Ticket.created_by_id`, `Ticket.assigned_to_id`, list filters, create path via acting user

## Context

Requirements distinguish:

- who **opened** the ticket (creator)—also the key for “export my tickets” CSV
- who is **responsible** for working it (assignee)—optional, changeable

Collapsing these into one “owner” field would break export semantics and make
reassignment destructive to audit history.

## Decision

Model two separate foreign keys:

- `created_by_id` — required, set from acting user at create time, not a casual PATCH field
- `assigned_to_id` — optional, mutable via PATCH

List API supports filtering by either id. CSV export (planned) is keyed off
**creator**, not assignee.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| Single `owner_id` | Simpler schema | Cannot reassign without losing creator; CSV “mine” becomes ambiguous |
| Assignee defaults to creator | Convenient UX | Still need both columns once reassignment exists; hides the distinction |
| Many-to-many watchers from day one | Flexible collaboration | Beyond Core MVP; comments cover discussion for now |

## Consequences

### Benefits

- Reassignment does not rewrite provenance.
- Creator-scoped export and filters remain well-defined.
- Matches how support desks actually work (reporter ≠ agent).

### Trade-offs / costs

- UI must explain two people on a ticket.
- Permissions (“only assignee may resolve”) are not enforced yet—only data model
  readiness.
- Creating a ticket still requires a seeded user for the acting-user header.

### Follow-ups

- Enforce role-based transition/assignment rules when auth arrives.
