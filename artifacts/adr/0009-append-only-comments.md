# ADR 0009: Append-only comments

- **Status:** Accepted
- **Date:** 2026-08-03
- **Related code:** `backend/app/models/comment.py`

## Context

Support threads are an audit trail as much as a chat UI. Editing or deleting
comments after the fact complicates accountability (“who said what when”) and
was not required for Core MVP.

## Decision

Model comments as **append-only** rows:

- belong to a ticket and an author
- store body + timestamps
- no update/delete API in the intended design

The ORM model exists early so the schema and relationships are ready; HTTP/UI for
comments can follow without redesigning history semantics.

## Alternatives considered

| Option | Why considered | Why not chosen |
|--------|----------------|----------------|
| Editable / soft-deletable comments | Familiar chat apps | Weakens audit story; more API surface |
| Embed comment blobs on the ticket row | Fewer tables | Poor querying/pagination; concurrent comment races |
| Full event sourcing for every ticket change | Perfect history | Far beyond assessment scope |

## Consequences

### Benefits

- Clear audit semantics once the API ships.
- Schema is ready without blocking ticket lifecycle delivery.
- Simpler concurrency model (inserts only).

### Trade-offs / costs

- Mistyped comments cannot be edited—workaround is a follow-up comment.
- Moderation/redaction would need a future policy (tombstones, not silent deletes).
- Until routes exist, the model is “schema-forward” relative to the UI.

### Follow-ups

- Add comment create/list endpoints and ticket-detail UI thread using this model.
