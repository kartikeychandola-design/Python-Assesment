import uuid
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_ticket_service
from app.domain.enums import TicketPriority, TicketStatus
from app.domain.exceptions import InvalidStatusTransitionError, TicketNotFoundError
from app.main import app
from app.models.ticket import Ticket
from app.services.ticket import (
    UNSET,
    CreateTicketCommand,
    ListTicketsQuery,
    TicketService,
    UpdateTicketCommand,
)


def make_ticket(*, status: TicketStatus = TicketStatus.OPEN) -> Ticket:
    timestamp = datetime(2026, 8, 3, 11, 0, tzinfo=UTC)
    return Ticket(
        id=uuid.uuid4(),
        title="Cannot access account",
        description="Access is denied.",
        priority=TicketPriority.HIGH,
        status=status,
        assigned_to_id=None,
        created_by_id=uuid.uuid4(),
        created_at=timestamp,
        updated_at=timestamp,
        version=1,
    )


@pytest.fixture
def service() -> Mock:
    return Mock(spec=TicketService)


@pytest.fixture
def client(service: Mock) -> TestClient:
    app.dependency_overrides[get_ticket_service] = lambda: service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_create_ticket_uses_acting_user_as_creator(
    client: TestClient,
    service: Mock,
) -> None:
    ticket = make_ticket()
    acting_user_id = ticket.created_by_id
    service.create_ticket.return_value = ticket

    response = client.post(
        "/api/v1/tickets",
        headers={"X-Acting-User-Id": str(acting_user_id)},
        json={
            "title": ticket.title,
            "description": ticket.description,
            "priority": ticket.priority.value,
            "assigned_to_id": None,
        },
    )

    assert response.status_code == 201
    service.create_ticket.assert_called_once_with(
        CreateTicketCommand(
            title=ticket.title,
            description=ticket.description,
            priority=ticket.priority,
            created_by_id=acting_user_id,
            assigned_to_id=None,
        )
    )


def test_create_ticket_requires_acting_user_header(
    client: TestClient,
    service: Mock,
) -> None:
    response = client.post(
        "/api/v1/tickets",
        json={
            "title": "Title",
            "description": "Description",
            "priority": "low",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert response.json()["error"]["details"]["fields"]
    service.create_ticket.assert_not_called()


def test_request_validation_uses_error_envelope(
    client: TestClient,
    service: Mock,
) -> None:
    response = client.post(
        "/api/v1/tickets",
        headers={"X-Acting-User-Id": str(uuid.uuid4())},
        json={
            "title": "",
            "description": "Description",
            "priority": "urgent",
        },
    )

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["message"] == "Request validation failed"
    assert "fields" in body["error"]["details"]
    service.create_ticket.assert_not_called()


def test_list_tickets_maps_query_parameters(
    client: TestClient,
    service: Mock,
) -> None:
    ticket = make_ticket()
    service.list_tickets.return_value = [ticket]

    response = client.get(
        "/api/v1/tickets",
        params={
            "status": "open",
            "priority": "high",
            "created_by_id": str(ticket.created_by_id),
            "q": "access",
            "limit": 10,
            "offset": 5,
        },
    )

    assert response.status_code == 200
    assert response.json()["items"][0]["id"] == str(ticket.id)
    service.list_tickets.assert_called_once_with(
        ListTicketsQuery(
            status=TicketStatus.OPEN,
            priority=TicketPriority.HIGH,
            created_by_id=ticket.created_by_id,
            search="access",
            limit=10,
            offset=5,
        )
    )


def test_patch_preserves_omitted_assignee(
    client: TestClient,
    service: Mock,
) -> None:
    ticket = make_ticket()
    service.update_ticket.return_value = ticket

    response = client.patch(
        f"/api/v1/tickets/{ticket.id}",
        json={"title": "Updated title"},
    )

    assert response.status_code == 200
    command = service.update_ticket.call_args.args[1]
    assert isinstance(command, UpdateTicketCommand)
    assert command.title == "Updated title"
    assert command.assigned_to_id is UNSET


def test_patch_null_assignee_requests_unassignment(
    client: TestClient,
    service: Mock,
) -> None:
    ticket = make_ticket()
    service.update_ticket.return_value = ticket

    response = client.patch(
        f"/api/v1/tickets/{ticket.id}",
        json={"assigned_to_id": None},
    )

    assert response.status_code == 200
    command = service.update_ticket.call_args.args[1]
    assert command.assigned_to_id is None


def test_invalid_transition_returns_stable_conflict_error(
    client: TestClient,
    service: Mock,
) -> None:
    ticket = make_ticket()
    service.transition_status.side_effect = InvalidStatusTransitionError(
        TicketStatus.OPEN,
        TicketStatus.CLOSED,
        frozenset({TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED}),
    )

    response = client.post(
        f"/api/v1/tickets/{ticket.id}/status",
        json={"status": "closed"},
    )

    assert response.status_code == 409
    assert response.json() == {
        "error": {
            "code": "invalid_status_transition",
            "message": "Cannot transition ticket from open to closed",
            "details": {
                "current_status": "open",
                "requested_status": "closed",
                "allowed_statuses": ["cancelled", "in_progress"],
            },
        }
    }


def test_missing_ticket_returns_not_found(
    client: TestClient,
    service: Mock,
) -> None:
    ticket_id = uuid.uuid4()
    service.get_ticket.side_effect = TicketNotFoundError(ticket_id)

    response = client.get(f"/api/v1/tickets/{ticket_id}")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "ticket_not_found",
            "message": f"Ticket {ticket_id} was not found",
            "details": {"ticket_id": str(ticket_id)},
        }
    }


def test_allowed_transitions_are_sorted_for_frontend(
    client: TestClient,
    service: Mock,
) -> None:
    ticket = make_ticket()
    service.get_ticket.return_value = ticket
    service.allowed_status_transitions.return_value = frozenset(
        {TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED}
    )

    response = client.get(f"/api/v1/tickets/{ticket.id}/allowed-transitions")

    assert response.status_code == 200
    assert response.json() == {
        "current_status": "open",
        "allowed_statuses": ["cancelled", "in_progress"],
    }
