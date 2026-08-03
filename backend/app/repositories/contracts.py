import uuid
from dataclasses import dataclass
from typing import Protocol

from app.domain.enums import TicketPriority, TicketStatus
from app.models.ticket import Ticket
from app.models.user import User


@dataclass(frozen=True, slots=True)
class TicketListCriteria:
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_to_id: uuid.UUID | None = None
    created_by_id: uuid.UUID | None = None
    search: str | None = None
    limit: int = 20
    offset: int = 0


class TicketRepository(Protocol):
    """Persistence operations required by ticket use cases."""

    def get_by_id(self, ticket_id: uuid.UUID) -> Ticket | None: ...

    def list(self, criteria: TicketListCriteria) -> list[Ticket]: ...

    def add(self, ticket: Ticket) -> None: ...


class UserRepository(Protocol):
    """User lookups required by ticket use cases."""

    def get_by_id(self, user_id: uuid.UUID) -> User | None: ...


class UnitOfWork(Protocol):
    """Atomic persistence boundary used by business services."""

    tickets: TicketRepository
    users: UserRepository

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
