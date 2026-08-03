import uuid

from app.domain.enums import TicketStatus


class DomainError(Exception):
    """Base class for expected business-rule failures."""


class TicketNotFoundError(DomainError):
    def __init__(self, ticket_id: uuid.UUID) -> None:
        self.ticket_id = ticket_id
        super().__init__(f"Ticket {ticket_id} was not found")


class UserUnavailableError(DomainError):
    def __init__(self, user_id: uuid.UUID, reason: str) -> None:
        self.user_id = user_id
        self.reason = reason
        super().__init__(f"User {user_id} is unavailable: {reason}")


class InvalidTicketDataError(DomainError):
    def __init__(self, field: str, reason: str) -> None:
        self.field = field
        self.reason = reason
        super().__init__(f"Invalid ticket {field}: {reason}")


class InvalidStatusTransitionError(DomainError):
    def __init__(
        self,
        current_status: TicketStatus,
        requested_status: TicketStatus,
        allowed_statuses: frozenset[TicketStatus],
    ) -> None:
        self.current_status = current_status
        self.requested_status = requested_status
        self.allowed_statuses = allowed_statuses
        super().__init__(
            f"Cannot transition ticket from {current_status.value} to {requested_status.value}"
        )
