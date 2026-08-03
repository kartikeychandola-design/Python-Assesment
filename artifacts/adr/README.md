# Architecture Decision Records (ADRs)

This folder captures **why** major design choices were made for the Support Ticket
Management System—not just what the code does today.

Each ADR records:

- the problem or force that prompted a decision
- the option we chose
- alternatives we considered
- the trade-offs we accepted

## How to read these

ADRs are ordered roughly by when the decision mattered in the project. Later ADRs
often depend on earlier ones (for example, the status machine assumes a layered
backend where domain rules are not buried in HTTP handlers).

Status meanings:

| Status | Meaning |
|--------|---------|
| Accepted | Current project decision |
| Superseded | Replaced by a later ADR |
| Deferred | Consciously postponed; reason recorded |

## Index

| ADR | Title | Status |
|-----|-------|--------|
| [0001](0001-modular-monolith-layering.md) | Modular monolith with layered backend | Accepted |
| [0002](0002-status-transition-isolation.md) | Status transitions isolated from field updates | Accepted |
| [0003](0003-mvp-acting-user-header.md) | MVP identity via `X-Acting-User-Id` | Accepted |
| [0004](0004-api-error-envelope.md) | Stable API error envelope | Accepted |
| [0005](0005-constrained-string-enums.md) | Constrained string enums instead of PostgreSQL native enums | Accepted |
| [0006](0006-uuid-keys-and-optimistic-locking.md) | UUID primary keys and optimistic ticket versioning | Accepted |
| [0007](0007-repository-protocols-and-uow.md) | Repository protocols and unit of work | Accepted |
| [0008](0008-creator-assignee-separation.md) | Creator and assignee as distinct ticket roles | Accepted |
| [0009](0009-append-only-comments.md) | Append-only comments | Accepted |
| [0010](0010-frontend-spa-routing.md) | React SPA with feature folders and lightweight History API routing | Accepted |
| [0011](0011-testing-strategy.md) | Unit tests with fakes plus PostgreSQL lifecycle integration tests | Accepted |
| [0012](0012-defer-alembic-and-real-auth.md) | Defer Alembic migrations and real authentication | Deferred |

## Template for new ADRs

```markdown
# ADR NNNN: Short title

- **Status:** Accepted | Deferred | Superseded
- **Date:** YYYY-MM-DD
- **Related code:** paths or modules

## Context

What problem or constraint forced a decision?

## Decision

What we chose to do.

## Alternatives considered

- Option A — why rejected
- Option B — why rejected

## Consequences

### Benefits
- ...

### Trade-offs / costs
- ...

### Follow-ups
- ...
```
