import uuid
from typing import Protocol

from app.models.ticket import Ticket
from app.models.user import User


class TicketRepository(Protocol):
    """Persistence operations required by ticket use cases."""

    def get_by_id(self, ticket_id: uuid.UUID) -> Ticket | None: ...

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
