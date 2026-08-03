import uuid

from sqlalchemy import Select, or_, select
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.user import User
from app.repositories.contracts import TicketListCriteria


class SqlAlchemyTicketRepository:
    """Persist and query tickets with SQLAlchemy 2.x statements."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, ticket_id: uuid.UUID) -> Ticket | None:
        return self._session.get(Ticket, ticket_id)

    def list(self, criteria: TicketListCriteria) -> list[Ticket]:
        statement = select(Ticket)
        statement = self._apply_filters(statement, criteria)
        statement = (
            statement.order_by(Ticket.updated_at.desc(), Ticket.id.desc())
            .limit(criteria.limit)
            .offset(criteria.offset)
        )
        return list(self._session.scalars(statement))

    def add(self, ticket: Ticket) -> None:
        self._session.add(ticket)

    @staticmethod
    def _apply_filters(
        statement: Select[tuple[Ticket]],
        criteria: TicketListCriteria,
    ) -> Select[tuple[Ticket]]:
        if criteria.status is not None:
            statement = statement.where(Ticket.status == criteria.status)
        if criteria.priority is not None:
            statement = statement.where(Ticket.priority == criteria.priority)
        if criteria.assigned_to_id is not None:
            statement = statement.where(Ticket.assigned_to_id == criteria.assigned_to_id)
        if criteria.created_by_id is not None:
            statement = statement.where(Ticket.created_by_id == criteria.created_by_id)
        if criteria.search:
            escaped_search = (
                criteria.search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            )
            pattern = f"%{escaped_search}%"
            statement = statement.where(
                or_(
                    Ticket.title.ilike(pattern, escape="\\"),
                    Ticket.description.ilike(pattern, escape="\\"),
                )
            )
        return statement


class SqlAlchemyUserRepository:
    """Read users required by business services."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, user_id: uuid.UUID) -> User | None:
        return self._session.get(User, user_id)


class SqlAlchemyUnitOfWork:
    """Coordinate repositories over one request-scoped transaction."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self.tickets = SqlAlchemyTicketRepository(session)
        self.users = SqlAlchemyUserRepository(session)

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()
