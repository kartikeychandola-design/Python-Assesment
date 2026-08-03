# ADR 0007: Repository protocols and unit of work

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/app/repositories/contracts.py`, `backend/app/repositories/sqlalchemy.py`, `backend/app/services/ticket.py`

## Context

`TicketService` must enforce create/update/list/transition rules without being
tied to SQLAlchemy sessions in unit tests. At the same time, production code needs
transactional commits (create ticket, bump version, reject stale writes).

## Decision

Define narrow **`typing.Protocol`** interfaces:

- `TicketRepository`
- `UserRepository`
- `UnitOfWork` (holds repositories + `commit` / `rollback`)

Provide a SQLAlchemy implementation for runtime, and in-memory fakes in unit tests.
Services depend on the protocols, not on concrete session types.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| Call SQLAlchemy `Session` directly from services | Less boilerplate | Unit tests require DB or heavy mocking; persistence leaks into use cases |
| Full ORM Active Record on models | Rapid CRUD | Encourages business rules on ORM objects; harder transition testing |
| CQRS / separate read models | Scale path | Unnecessary complexity for current query set |

## Consequences

### Benefits

- Service tests run fast with fakes and still prove transition rules.
- Persistence details (joins, flush order) stay behind the UoW boundary.
- Clear seam for future comment/CSV repositories.

### Trade-offs / costs

- Protocol + SQLAlchemy dual maintenance when adding query methods.
- Risk of “repository method sprawl” if list filters grow without design.
- Not a full ports-and-adapters framework—just enough isolation.

### Follow-ups

- Add comment repository through the same UoW when comments API lands.
