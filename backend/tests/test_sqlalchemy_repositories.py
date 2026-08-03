import uuid
from unittest.mock import Mock

from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Session

from app.domain.enums import TicketPriority, TicketStatus
from app.repositories.contracts import TicketListCriteria
from app.repositories.sqlalchemy import (
    SqlAlchemyTicketRepository,
    SqlAlchemyUnitOfWork,
)


def test_ticket_repository_builds_filtered_bounded_query() -> None:
    session = Mock(spec=Session)
    session.scalars.return_value = []
    creator_id = uuid.uuid4()
    assignee_id = uuid.uuid4()

    result = SqlAlchemyTicketRepository(session).list(
        TicketListCriteria(
            status=TicketStatus.OPEN,
            priority=TicketPriority.HIGH,
            assigned_to_id=assignee_id,
            created_by_id=creator_id,
            search="100% access",
            limit=10,
            offset=5,
        )
    )

    statement = session.scalars.call_args.args[0]
    compiled = str(
        statement.compile(
            dialect=postgresql.dialect(),
            compile_kwargs={"literal_binds": True},
        )
    )
    assert result == []
    assert "tickets.status = 'open'" in compiled
    assert "tickets.priority = 'high'" in compiled
    assert f"tickets.assigned_to_id = '{assignee_id}'" in compiled
    assert f"tickets.created_by_id = '{creator_id}'" in compiled
    assert "ORDER BY tickets.updated_at DESC, tickets.id DESC" in compiled
    assert "LIMIT 10 OFFSET 5" in compiled
    assert "100\\\\%% access" in compiled


def test_unit_of_work_delegates_transaction_control() -> None:
    session = Mock(spec=Session)
    unit_of_work = SqlAlchemyUnitOfWork(session)

    unit_of_work.commit()
    unit_of_work.rollback()

    session.commit.assert_called_once_with()
    session.rollback.assert_called_once_with()
