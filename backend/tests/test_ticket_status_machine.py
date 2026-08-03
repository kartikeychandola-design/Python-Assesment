import pytest

from app.domain.enums import TicketStatus
from app.domain.exceptions import InvalidStatusTransitionError
from app.domain.transitions import (
    ALLOWED_STATUS_TRANSITIONS,
    TicketStatusMachine,
)


@pytest.fixture
def status_machine() -> TicketStatusMachine:
    return TicketStatusMachine()


def test_transition_map_covers_every_status() -> None:
    assert frozenset(ALLOWED_STATUS_TRANSITIONS) == frozenset(TicketStatus)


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
def test_allowed_edges_are_accepted(
    status_machine: TicketStatusMachine,
    current_status: TicketStatus,
    requested_status: TicketStatus,
) -> None:
    assert status_machine.can_transition(current_status, requested_status)
    assert status_machine.transition(current_status, requested_status) is requested_status


@pytest.mark.parametrize(
    ("current_status", "requested_status"),
    [
        (current_status, requested_status)
        for current_status in TicketStatus
        for requested_status in TicketStatus
        if requested_status not in ALLOWED_STATUS_TRANSITIONS[current_status]
    ],
)
def test_disallowed_edges_are_rejected(
    status_machine: TicketStatusMachine,
    current_status: TicketStatus,
    requested_status: TicketStatus,
) -> None:
    assert not status_machine.can_transition(current_status, requested_status)

    with pytest.raises(InvalidStatusTransitionError) as error:
        status_machine.transition(current_status, requested_status)

    assert error.value.current_status is current_status
    assert error.value.requested_status is requested_status
    assert error.value.allowed_statuses == ALLOWED_STATUS_TRANSITIONS[current_status]


def test_terminal_statuses_have_no_outgoing_edges(
    status_machine: TicketStatusMachine,
) -> None:
    assert status_machine.allowed_from(TicketStatus.CLOSED) == frozenset()
    assert status_machine.allowed_from(TicketStatus.CANCELLED) == frozenset()


def test_same_status_is_rejected_unless_explicitly_allowed(
    status_machine: TicketStatusMachine,
) -> None:
    for status in TicketStatus:
        with pytest.raises(InvalidStatusTransitionError):
            status_machine.transition(status, status)


def test_allowed_from_exposes_next_steps_for_ui(
    status_machine: TicketStatusMachine,
) -> None:
    assert status_machine.allowed_from(TicketStatus.OPEN) == frozenset(
        {
            TicketStatus.IN_PROGRESS,
            TicketStatus.CANCELLED,
        }
    )
