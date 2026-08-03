import uuid
from dataclasses import dataclass

from app.domain.enums import TicketPriority, TicketStatus
from app.domain.exceptions import (
    InvalidTicketDataError,
    TicketNotFoundError,
    UserUnavailableError,
)
from app.domain.transitions import DEFAULT_TICKET_STATUS_MACHINE, TicketStatusMachine
from app.models.ticket import Ticket
from app.models.user import User
from app.repositories.contracts import TicketListCriteria, UnitOfWork


class _UnsetType:
    """Distinguish an omitted update field from an explicit null assignment."""

    __slots__ = ()


UNSET = _UnsetType()


@dataclass(frozen=True, slots=True)
class CreateTicketCommand:
    title: str
    description: str
    priority: TicketPriority
    created_by_id: uuid.UUID
    assigned_to_id: uuid.UUID | None = None


@dataclass(frozen=True, slots=True)
class UpdateTicketCommand:
    title: str | _UnsetType = UNSET
    description: str | _UnsetType = UNSET
    priority: TicketPriority | _UnsetType = UNSET
    assigned_to_id: uuid.UUID | None | _UnsetType = UNSET


@dataclass(frozen=True, slots=True)
class ListTicketsQuery:
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_to_id: uuid.UUID | None = None
    created_by_id: uuid.UUID | None = None
    search: str | None = None
    limit: int = 20
    offset: int = 0


class TicketService:
    """Execute ticket use cases independently of HTTP and SQLAlchemy queries."""

    def __init__(
        self,
        unit_of_work: UnitOfWork,
        status_machine: TicketStatusMachine | None = None,
    ) -> None:
        self._unit_of_work = unit_of_work
        self._status_machine = status_machine or DEFAULT_TICKET_STATUS_MACHINE

    def get_ticket(self, ticket_id: uuid.UUID) -> Ticket:
        return self._require_ticket(ticket_id)

    def list_tickets(self, query: ListTicketsQuery) -> list[Ticket]:
        if not 1 <= query.limit <= 100:
            raise InvalidTicketDataError("limit", "must be between 1 and 100")
        if query.offset < 0:
            raise InvalidTicketDataError("offset", "must be zero or greater")

        assigned_to_id = query.assigned_to_id
        if assigned_to_id is not None:
            assigned_to_id = self._require_uuid(assigned_to_id, "assigned_to_id")

        created_by_id = query.created_by_id
        if created_by_id is not None:
            created_by_id = self._require_uuid(created_by_id, "created_by_id")

        search = query.search.strip() if query.search else None
        return self._unit_of_work.tickets.list(
            TicketListCriteria(
                status=query.status,
                priority=query.priority,
                assigned_to_id=assigned_to_id,
                created_by_id=created_by_id,
                search=search,
                limit=query.limit,
                offset=query.offset,
            )
        )

    def create_ticket(self, command: CreateTicketCommand) -> Ticket:
        title = self._normalize_required_text(command.title, "title", maximum_length=200)
        description = self._normalize_required_text(command.description, "description")
        priority = self._require_priority(command.priority)
        creator_id = self._require_uuid(command.created_by_id, "created_by_id")
        self._require_available_user(creator_id)

        assignee_id = command.assigned_to_id
        if assignee_id is not None:
            assignee_id = self._require_uuid(assignee_id, "assigned_to_id")
            self._require_available_user(assignee_id)

        ticket = Ticket(
            id=uuid.uuid4(),
            title=title,
            description=description,
            priority=priority,
            status=TicketStatus.OPEN,
            created_by_id=creator_id,
            assigned_to_id=assignee_id,
            version=1,
        )
        self._unit_of_work.tickets.add(ticket)
        self._commit()
        return ticket

    def update_ticket(
        self,
        ticket_id: uuid.UUID,
        command: UpdateTicketCommand,
    ) -> Ticket:
        ticket = self._require_ticket(ticket_id)
        has_update = False
        title = ticket.title
        description = ticket.description
        priority = ticket.priority
        assignee_id = ticket.assigned_to_id

        if command.title is not UNSET:
            title = self._normalize_required_text(
                command.title,
                "title",
                maximum_length=200,
            )
            has_update = True

        if command.description is not UNSET:
            description = self._normalize_required_text(
                command.description,
                "description",
            )
            has_update = True

        if command.priority is not UNSET:
            priority = self._require_priority(command.priority)
            has_update = True

        if command.assigned_to_id is not UNSET:
            assignee_id = command.assigned_to_id
            if assignee_id is not None:
                assignee_id = self._require_uuid(assignee_id, "assigned_to_id")
                self._require_available_user(assignee_id)
            has_update = True

        if not has_update:
            raise InvalidTicketDataError("update", "at least one field must be supplied")

        ticket.title = title
        ticket.description = description
        ticket.priority = priority
        ticket.assigned_to_id = assignee_id
        self._commit()
        return ticket

    def transition_status(
        self,
        ticket_id: uuid.UUID,
        requested_status: TicketStatus,
    ) -> Ticket:
        ticket = self._require_ticket(ticket_id)
        if not isinstance(requested_status, TicketStatus):
            raise InvalidTicketDataError("status", "must be a supported ticket status")

        ticket.status = self._status_machine.transition(ticket.status, requested_status)
        self._commit()
        return ticket

    def allowed_status_transitions(self, ticket_id: uuid.UUID) -> frozenset[TicketStatus]:
        ticket = self._require_ticket(ticket_id)
        return self._status_machine.allowed_from(ticket.status)

    def _require_ticket(self, ticket_id: uuid.UUID) -> Ticket:
        ticket_id = self._require_uuid(ticket_id, "ticket_id")
        ticket = self._unit_of_work.tickets.get_by_id(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(ticket_id)
        return ticket

    def _require_available_user(self, user_id: uuid.UUID) -> User:
        user = self._unit_of_work.users.get_by_id(user_id)
        if user is None:
            raise UserUnavailableError(user_id, "not found")
        if not user.is_active:
            raise UserUnavailableError(user_id, "inactive")
        return user

    @staticmethod
    def _normalize_required_text(
        value: object,
        field: str,
        *,
        maximum_length: int | None = None,
    ) -> str:
        if not isinstance(value, str):
            raise InvalidTicketDataError(field, "must be a string")
        normalized = value.strip()
        if not normalized:
            raise InvalidTicketDataError(field, "must not be blank")
        if maximum_length is not None and len(normalized) > maximum_length:
            raise InvalidTicketDataError(
                field,
                f"must contain at most {maximum_length} characters",
            )
        return normalized

    @staticmethod
    def _require_priority(value: object) -> TicketPriority:
        if not isinstance(value, TicketPriority):
            raise InvalidTicketDataError("priority", "must be a supported ticket priority")
        return value

    @staticmethod
    def _require_uuid(value: object, field: str) -> uuid.UUID:
        if not isinstance(value, uuid.UUID):
            raise InvalidTicketDataError(field, "must be a UUID")
        return value

    def _commit(self) -> None:
        try:
            self._unit_of_work.commit()
        except Exception:
            self._unit_of_work.rollback()
            raise
