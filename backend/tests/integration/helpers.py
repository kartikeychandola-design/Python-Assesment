import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.domain.enums import TicketPriority, TicketStatus, UserRole
from app.models import Ticket, User


def create_ticket_via_api(client: TestClient, creator_id: uuid.UUID) -> dict:
    response = client.post(
        "/api/v1/tickets",
        headers={"X-Acting-User-Id": str(creator_id)},
        json={
            "title": "Lifecycle verification ticket",
            "description": "Used to verify status transitions end to end.",
            "priority": TicketPriority.MEDIUM.value,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def seed_user(db_session: Session) -> User:
    user = User(
        id=uuid.uuid4(),
        name="Lifecycle Agent",
        email=f"agent-{uuid.uuid4()}@example.com",
        role=UserRole.AGENT,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    return user


def seed_ticket(
    db_session: Session,
    *,
    creator: User,
    status: TicketStatus,
) -> Ticket:
    ticket = Ticket(
        id=uuid.uuid4(),
        title=f"Seeded {status.value} ticket",
        description="Seeded for invalid transition coverage.",
        priority=TicketPriority.LOW,
        status=status,
        created_by_id=creator.id,
        assigned_to_id=None,
        version=1,
    )
    db_session.add(ticket)
    db_session.commit()
    return ticket


def transition(client: TestClient, ticket_id: str, status: TicketStatus):
    return client.post(
        f"/api/v1/tickets/{ticket_id}/status",
        json={"status": status.value},
    )


def fetch_ticket(client: TestClient, ticket_id: str) -> dict:
    response = client.get(f"/api/v1/tickets/{ticket_id}")
    assert response.status_code == 200, response.text
    return response.json()
