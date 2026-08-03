import uuid

from sqlalchemy import CheckConstraint, inspect
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.domain.enums import TicketPriority, TicketStatus
from app.models import Ticket


def test_ticket_model_has_expected_columns_and_defaults() -> None:
    columns = Ticket.__table__.columns

    assert columns.id.primary_key
    assert not columns.title.nullable
    assert columns.title.type.length == 200
    assert not columns.description.nullable
    assert columns.priority.type.enums == ["low", "medium", "high"]
    assert columns.status.type.enums == [
        "open",
        "in_progress",
        "resolved",
        "closed",
        "cancelled",
    ]
    assert columns.status.default.arg is TicketStatus.OPEN
    assert columns.assigned_to_id.nullable
    assert not columns.created_by_id.nullable
    assert not columns.version.nullable


def test_ticket_foreign_keys_restrict_user_deletion() -> None:
    columns = Ticket.__table__.columns

    assigned_foreign_key = next(iter(columns.assigned_to_id.foreign_keys))
    creator_foreign_key = next(iter(columns.created_by_id.foreign_keys))

    assert assigned_foreign_key.target_fullname == "users.id"
    assert assigned_foreign_key.ondelete == "RESTRICT"
    assert creator_foreign_key.target_fullname == "users.id"
    assert creator_foreign_key.ondelete == "RESTRICT"


def test_ticket_has_query_aligned_indexes() -> None:
    index_names = {index.name for index in Ticket.__table__.indexes}

    assert index_names == {
        "ix_tickets_updated_id",
        "ix_tickets_creator_created_id",
        "ix_tickets_assignee_status_updated_id",
        "ix_tickets_status_updated_id",
    }


def test_ticket_has_named_domain_constraints() -> None:
    constraint_names = {
        constraint.name
        for constraint in Ticket.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert {
        "ck_tickets_title_not_blank",
        "ck_tickets_description_not_blank",
        "ck_tickets_version_positive",
        "ck_tickets_ticket_priority",
        "ck_tickets_ticket_status",
    }.issubset(constraint_names)


def test_ticket_relationships_require_explicit_loading() -> None:
    relationships = inspect(Ticket).relationships

    assert relationships.creator.lazy == "raise"
    assert relationships.assignee.lazy == "raise"
    assert relationships.creator.back_populates == "created_tickets"
    assert relationships.assignee.back_populates == "assigned_tickets"


def test_ticket_uses_optimistic_versioning() -> None:
    assert inspect(Ticket).version_id_col is Ticket.__table__.columns.version


def test_ticket_uses_numeric_database_version_default() -> None:
    ddl = str(CreateTable(Ticket.__table__).compile(dialect=postgresql.dialect()))

    assert "version INTEGER DEFAULT 1 NOT NULL" in ddl


def test_ticket_accepts_domain_values() -> None:
    creator_id = uuid.uuid4()
    ticket = Ticket(
        title="Cannot access account",
        description="The requester receives an access denied message.",
        priority=TicketPriority.HIGH,
        created_by_id=creator_id,
    )

    assert ticket.priority is TicketPriority.HIGH
    assert ticket.created_by_id == creator_id
