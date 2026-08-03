from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm.exc import StaleDataError

from app.api.errors import register_exception_handlers
from app.domain.enums import TicketStatus
from app.domain.exceptions import (
    InvalidStatusTransitionError,
    InvalidTicketDataError,
    TicketNotFoundError,
    UserUnavailableError,
)
import uuid


def create_error_app() -> FastAPI:
    application = FastAPI()
    register_exception_handlers(application)

    @application.get("/raise/not-found")
    def raise_not_found() -> None:
        raise TicketNotFoundError(uuid.UUID("11111111-1111-1111-1111-111111111111"))

    @application.get("/raise/user-unavailable")
    def raise_user_unavailable() -> None:
        raise UserUnavailableError(
            uuid.UUID("22222222-2222-2222-2222-222222222222"),
            "inactive",
        )

    @application.get("/raise/invalid-data")
    def raise_invalid_data() -> None:
        raise InvalidTicketDataError("title", "must not be blank")

    @application.get("/raise/invalid-transition")
    def raise_invalid_transition() -> None:
        raise InvalidStatusTransitionError(
            TicketStatus.OPEN,
            TicketStatus.CLOSED,
            frozenset({TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED}),
        )

    @application.get("/raise/stale")
    def raise_stale() -> None:
        raise StaleDataError()

    @application.post("/validate")
    def validate_payload(payload: dict[str, str]) -> dict[str, str]:
        return payload

    return application


def test_domain_and_concurrency_errors_use_error_envelope() -> None:
    client = TestClient(create_error_app())

    not_found = client.get("/raise/not-found")
    assert not_found.status_code == 404
    assert not_found.json()["error"]["code"] == "ticket_not_found"
    assert "details" in not_found.json()["error"]

    unavailable = client.get("/raise/user-unavailable")
    assert unavailable.status_code == 422
    assert unavailable.json()["error"]["code"] == "user_unavailable"
    assert unavailable.json()["error"]["details"]["reason"] == "inactive"

    invalid_data = client.get("/raise/invalid-data")
    assert invalid_data.status_code == 422
    assert invalid_data.json()["error"] == {
        "code": "invalid_ticket_data",
        "message": "Invalid ticket title: must not be blank",
        "details": {
            "fields": [{"field": "title", "message": "must not be blank"}],
        },
    }

    conflict = client.get("/raise/invalid-transition")
    assert conflict.status_code == 409
    assert conflict.json()["error"]["code"] == "invalid_status_transition"
    assert conflict.json()["error"]["details"]["allowed_statuses"] == [
        "cancelled",
        "in_progress",
    ]

    stale = client.get("/raise/stale")
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "concurrent_ticket_update"
    assert "details" not in stale.json()["error"]
