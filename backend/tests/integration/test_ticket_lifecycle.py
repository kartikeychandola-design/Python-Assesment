import pytest

from app.domain.enums import TicketStatus
from app.domain.transitions import ALLOWED_STATUS_TRANSITIONS
from tests.integration.helpers import (
    create_ticket_via_api,
    fetch_ticket,
    seed_ticket,
    transition,
)


def test_happy_path_lifecycle_persists_each_valid_transition(client, active_user) -> None:
    """
    Scenario: a newly created ticket walks the primary support path.

    open -> in_progress -> resolved -> closed

    Each step must succeed over HTTP and remain visible on a fresh read.
    """

    ticket = create_ticket_via_api(client, active_user.id)
    ticket_id = ticket["id"]
    assert ticket["status"] == TicketStatus.OPEN.value

    for next_status in (
        TicketStatus.IN_PROGRESS,
        TicketStatus.RESOLVED,
        TicketStatus.CLOSED,
    ):
        response = transition(client, ticket_id, next_status)
        assert response.status_code == 200, response.text
        assert response.json()["status"] == next_status.value
        assert fetch_ticket(client, ticket_id)["status"] == next_status.value


@pytest.mark.parametrize(
    "starting_status",
    [TicketStatus.OPEN, TicketStatus.IN_PROGRESS],
)
def test_cancellation_paths_persist(
    client,
    active_user,
    db_session,
    starting_status: TicketStatus,
) -> None:
    """
    Scenario: work can be cancelled from open or in-progress and stays cancelled.
    """

    ticket = seed_ticket(db_session, creator=active_user, status=starting_status)

    response = transition(client, str(ticket.id), TicketStatus.CANCELLED)

    assert response.status_code == 200, response.text
    assert response.json()["status"] == TicketStatus.CANCELLED.value
    assert fetch_ticket(client, str(ticket.id))["status"] == TicketStatus.CANCELLED.value


@pytest.mark.parametrize(
    ("current_status", "requested_status"),
    [
        (current_status, requested_status)
        for current_status in TicketStatus
        for requested_status in TicketStatus
        if requested_status not in ALLOWED_STATUS_TRANSITIONS[current_status]
    ],
)
def test_invalid_lifecycle_transitions_are_rejected_and_not_persisted(
    client,
    active_user,
    db_session,
    current_status: TicketStatus,
    requested_status: TicketStatus,
) -> None:
    """
    Scenario: any disallowed move is rejected with 409 and leaves DB status unchanged.

    Covers skips, reverse moves, same-status no-ops, and moves from terminal states.
    """

    ticket = seed_ticket(db_session, creator=active_user, status=current_status)

    response = transition(client, str(ticket.id), requested_status)

    assert response.status_code == 409, response.text
    body = response.json()
    assert body["error"]["code"] == "invalid_status_transition"
    assert body["error"]["details"]["current_status"] == current_status.value
    assert body["error"]["details"]["requested_status"] == requested_status.value
    assert body["error"]["details"]["allowed_statuses"] == sorted(
        status.value for status in ALLOWED_STATUS_TRANSITIONS[current_status]
    )
    assert fetch_ticket(client, str(ticket.id))["status"] == current_status.value
