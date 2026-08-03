import uuid
from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.repositories.sqlalchemy import SqlAlchemyUnitOfWork
from app.services.ticket import TicketService

DatabaseSession = Annotated[Session, Depends(get_db_session)]
ActingUserId = Annotated[uuid.UUID, Header(alias="X-Acting-User-Id")]


def get_ticket_service(session: DatabaseSession) -> TicketService:
    """Build a ticket service over the request-scoped transaction."""

    return TicketService(SqlAlchemyUnitOfWork(session))


TicketServiceDependency = Annotated[TicketService, Depends(get_ticket_service)]
