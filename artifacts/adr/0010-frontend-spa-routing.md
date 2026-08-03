# ADR 0010: React SPA with feature folders and lightweight History API routing

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `frontend/`, `frontend/src/features/tickets/`, `frontend/src/routes/`

## Context

Core MVP needs a usable list + detail UI against the FastAPI backend. We wanted
TypeScript, Vite, and a structure that can grow (create form, comments, export)
without adopting a large frontend framework stack early. React Router advisories
and dependency weight also pushed us to keep routing minimal.

## Decision

1. **Vite + React + TypeScript** SPA, proxying `/api` to the backend in development.
2. **Feature-first folders** (`features/tickets`) so list/detail own their server
   state and UI together.
3. A **small History API router** (`AppRouter` + `navigation.ts`) for
   `/tickets` and `/tickets/:id`—no `react-router` dependency.
4. Shared HTTP client under `src/api/` that understands the error envelope
   (ADR 0004).

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| React Router (data APIs) | Standard SPA routing | Extra dependency/advisory surface for two routes; can revisit later |
| Next.js / full-stack React | SSR and file routing | Stack was locked to separate FastAPI backend; overscopes hosting |
| Server-rendered templates from FastAPI | One deployable | Weaker TypeScript UI story; assessment stack called for React |
| Global state library (Redux/Zustand) | Shared cache | Premature; page-owned fetch state is enough for list/detail |

## Consequences

### Benefits

- Minimal dependency footprint; easy to reason about navigation.
- Feature folders keep ticket UI cohesive as screens grow.
- Proxy keeps browser calls same-origin in local dev.

### Trade-offs / costs

- Custom router lacks nested routes, loaders, and battle-tested edge cases.
- No ticket create page yet—operators use API/docs or will need a new feature
  module.
- Deep-linking beyond list/detail must be added manually.

### Follow-ups

- Add create + comments features under `features/tickets` (or sibling features).
- Reconsider React Router if route graph grows past a handful of screens.
