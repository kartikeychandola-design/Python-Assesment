import uuid

import pytest

from app.domain.enums import TicketPriority, TicketStatus, UserRole
from app.domain.exceptions import (
    InvalidStatusTransitionError,
    InvalidTicketDataError,
    TicketNotFoundError,
    UserUnavailableError,
)
from app.domain.transitions import ALLOWED_STATUS_TRANSITIONS
from app.models.ticket import Ticket
from app.models.user import User
from app.repositories.contracts import TicketListCriteria
from app.services.ticket import (
    CreateTicketCommand,
    ListTicketsQuery,
    TicketService,
    UpdateTicketCommand,
)


class FakeTicketRepository:
    def __init__(self, tickets: list[Ticket] | None = None) -> None:
        self.items = {ticket.id: ticket for ticket in tickets or []}
        self.last_criteria: TicketListCriteria | None = None

    def get_by_id(self, ticket_id: uuid.UUID) -> Ticket | None:
        return self.items.get(ticket_id)

    def list(self, criteria: TicketListCriteria) -> list[Ticket]:
        self.last_criteria = criteria
        return list(self.items.values())

    def add(self, ticket: Ticket) -> None:
        self.items[ticket.id] = ticket


class FakeUserRepository:
    def __init__(self, users: list[User]) -> None:
        self.items = {user.id: user for user in users}

    def get_by_id(self, user_id: uuid.UUID) -> User | None:
        return self.items.get(user_id)


class FakeUnitOfWork:
    def __init__(
        self,
        *,
        users: list[User],
        tickets: list[Ticket] | None = None,
        commit_error: Exception | None = None,
    ) -> None:
        self.users = FakeUserRepository(users)
        self.tickets = FakeTicketRepository(tickets)
        self.commit_error = commit_error
        self.commit_count = 0
        self.rollback_count = 0

    def commit(self) -> None:
        self.commit_count += 1
        if self.commit_error is not None:
            raise self.commit_error

    def rollback(self) -> None:
        self.rollback_count += 1


def make_user(*, is_active: bool = True) -> User:
    return User(
        id=uuid.uuid4(),
        name="Support User",
        email=f"{uuid.uuid4()}@example.com",
        role=UserRole.AGENT,
        is_active=is_active,
    )


def make_ticket(creator: User, *, status: TicketStatus = TicketStatus.OPEN) -> Ticket:
    return Ticket(
        id=uuid.uuid4(),
        title="Original title",
        description="Original description",
        priority=TicketPriority.MEDIUM,
        status=status,
        created_by_id=creator.id,
        assigned_to_id=None,
        version=1,
    )


def test_list_tickets_passes_validated_criteria_to_repository() -> None:
    creator = make_user()
    ticket = make_ticket(creator)
    unit_of_work = FakeUnitOfWork(users=[creator], tickets=[ticket])

    result = TicketService(unit_of_work).list_tickets(
        ListTicketsQuery(
            status=TicketStatus.OPEN,
            priority=TicketPriority.MEDIUM,
            created_by_id=creator.id,
            search="  access  ",
            limit=10,
            offset=5,
        )
    )

    assert result == [ticket]
    assert unit_of_work.tickets.last_criteria == TicketListCriteria(
        status=TicketStatus.OPEN,
        priority=TicketPriority.MEDIUM,
        created_by_id=creator.id,
        search="access",
        limit=10,
        offset=5,
    )


@pytest.mark.parametrize(
    "query",
    [
        ListTicketsQuery(limit=0),
        ListTicketsQuery(limit=101),
        ListTicketsQuery(offset=-1),
    ],
)
def test_list_tickets_rejects_invalid_pagination(query: ListTicketsQuery) -> None:
    with pytest.raises(InvalidTicketDataError):
        TicketService(FakeUnitOfWork(users=[])).list_tickets(query)


def test_create_ticket_normalizes_data_and_commits() -> None:
    creator = make_user()
    assignee = make_user()
    unit_of_work = FakeUnitOfWork(users=[creator, assignee])
    service = TicketService(unit_of_work)

    ticket = service.create_ticket(
        CreateTicketCommand(
            title="  Cannot access account  ",
            description="  Access is denied.  ",
            priority=TicketPriority.HIGH,
            created_by_id=creator.id,
            assigned_to_id=assignee.id,
        )
    )

    assert ticket.title == "Cannot access account"
    assert ticket.description == "Access is denied."
    assert ticket.status is TicketStatus.OPEN
    assert ticket.created_by_id == creator.id
    assert ticket.assigned_to_id == assignee.id
    assert unit_of_work.tickets.items[ticket.id] is ticket
    assert unit_of_work.commit_count == 1


@pytest.mark.parametrize(
    ("field", "command"),
    [
        (
            "title",
            CreateTicketCommand(
                title=" ",
                description="Description",
                priority=TicketPriority.LOW,
                created_by_id=uuid.uuid4(),
            ),
        ),
        (
            "description",
            CreateTicketCommand(
                title="Title",
                description="\n",
                priority=TicketPriority.LOW,
                created_by_id=uuid.uuid4(),
            ),
        ),
    ],
)
def test_create_ticket_rejects_blank_required_text(
    field: str,
    command: CreateTicketCommand,
) -> None:
    unit_of_work = FakeUnitOfWork(users=[])

    with pytest.raises(InvalidTicketDataError) as error:
        TicketService(unit_of_work).create_ticket(command)

    assert error.value.field == field
    assert unit_of_work.commit_count == 0


def test_create_ticket_requires_available_creator() -> None:
    creator_id = uuid.uuid4()
    service = TicketService(FakeUnitOfWork(users=[]))

    with pytest.raises(UserUnavailableError, match="not found"):
        service.create_ticket(
            CreateTicketCommand(
                title="Title",
                description="Description",
                priority=TicketPriority.LOW,
                created_by_id=creator_id,
            )
        )


def test_create_ticket_rejects_inactive_assignee() -> None:
    creator = make_user()
    assignee = make_user(is_active=False)
    service = TicketService(FakeUnitOfWork(users=[creator, assignee]))

    with pytest.raises(UserUnavailableError, match="inactive"):
        service.create_ticket(
            CreateTicketCommand(
                title="Title",
                description="Description",
                priority=TicketPriority.LOW,
                created_by_id=creator.id,
                assigned_to_id=assignee.id,
            )
        )


def test_update_ticket_changes_editable_fields_and_allows_unassignment() -> None:
    creator = make_user()
    ticket = make_ticket(creator)
    ticket.assigned_to_id = make_user().id
    unit_of_work = FakeUnitOfWork(users=[creator], tickets=[ticket])

    updated = TicketService(unit_of_work).update_ticket(
        ticket.id,
        UpdateTicketCommand(
            title="  Updated title ",
            description=" Updated description ",
            priority=TicketPriority.HIGH,
            assigned_to_id=None,
        ),
    )

    assert updated.title == "Updated title"
    assert updated.description == "Updated description"
    assert updated.priority is TicketPriority.HIGH
    assert updated.assigned_to_id is None
    assert updated.created_by_id == creator.id
    assert unit_of_work.commit_count == 1


def test_update_ticket_rejects_empty_update() -> None:
    creator = make_user()
    ticket = make_ticket(creator)
    service = TicketService(FakeUnitOfWork(users=[creator], tickets=[ticket]))

    with pytest.raises(InvalidTicketDataError, match="at least one field"):
        service.update_ticket(ticket.id, UpdateTicketCommand())


def test_update_validation_failure_does_not_partially_mutate_ticket() -> None:
    creator = make_user()
    ticket = make_ticket(creator)
    service = TicketService(FakeUnitOfWork(users=[creator], tickets=[ticket]))

    with pytest.raises(UserUnavailableError):
        service.update_ticket(
            ticket.id,
            UpdateTicketCommand(
                title="Changed too early",
                assigned_to_id=uuid.uuid4(),
            ),
        )

    assert ticket.title == "Original title"


@pytest.mark.parametrize(
    ("current_status", "requested_status"),
    [
        (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
        (TicketStatus.OPEN, TicketStatus.CANCELLED),
        (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
        (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED),
        (TicketStatus.RESOLVED, TicketStatus.CLOSED),
    ],
)
def test_valid_status_transitions_succeed(
    current_status: TicketStatus,
    requested_status: TicketStatus,
) -> None:
    creator = make_user()
    ticket = make_ticket(creator, status=current_status)
    unit_of_work = FakeUnitOfWork(users=[creator], tickets=[ticket])

    transitioned = TicketService(unit_of_work).transition_status(ticket.id, requested_status)

    assert transitioned.status is requested_status
    assert unit_of_work.commit_count == 1


@pytest.mark.parametrize(
    ("current_status", "requested_status"),
    [
        (current_status, requested_status)
        for current_status in TicketStatus
        for requested_status in TicketStatus
        if requested_status not in ALLOWED_STATUS_TRANSITIONS[current_status]
    ],
)
def test_invalid_status_transitions_are_rejected(
    current_status: TicketStatus,
    requested_status: TicketStatus,
) -> None:
    creator = make_user()
    ticket = make_ticket(creator, status=current_status)
    unit_of_work = FakeUnitOfWork(users=[creator], tickets=[ticket])

    with pytest.raises(InvalidStatusTransitionError):
        TicketService(unit_of_work).transition_status(ticket.id, requested_status)

    assert ticket.status is current_status
    assert unit_of_work.commit_count == 0


def test_allowed_status_transitions_expose_next_steps() -> None:
    creator = make_user()
    ticket = make_ticket(creator, status=TicketStatus.IN_PROGRESS)
    service = TicketService(FakeUnitOfWork(users=[creator], tickets=[ticket]))

    assert service.allowed_status_transitions(ticket.id) == frozenset(
        {
            TicketStatus.RESOLVED,
            TicketStatus.CANCELLED,
        }
    )


def test_missing_ticket_raises_domain_error() -> None:
    service = TicketService(FakeUnitOfWork(users=[]))

    with pytest.raises(TicketNotFoundError):
        service.get_ticket(uuid.uuid4())


def test_failed_commit_rolls_back_and_preserves_error() -> None:
    creator = make_user()
    ticket = make_ticket(creator)
    failure = RuntimeError("write failed")
    unit_of_work = FakeUnitOfWork(
        users=[creator],
        tickets=[ticket],
        commit_error=failure,
    )

    with pytest.raises(RuntimeError, match="write failed"):
        TicketService(unit_of_work).update_ticket(
            ticket.id,
            UpdateTicketCommand(title="Updated"),
        )

    assert unit_of_work.rollback_count == 1
