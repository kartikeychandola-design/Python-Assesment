import uuid
from typing import Annotated

from fastapi import APIRouter, Query, status

from app.api.deps import ActingUserId, TicketServiceDependency
from app.domain.enums import TicketPriority, TicketStatus
from app.schemas.ticket import (
    AllowedTransitionsResponse,
    TicketCreateRequest,
    TicketListResponse,
    TicketResponse,
    TicketStatusRequest,
    TicketUpdateRequest,
)
from app.services.ticket import (
    CreateTicketCommand,
    ListTicketsQuery,
    UpdateTicketCommand,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(
    request: TicketCreateRequest,
    acting_user_id: ActingUserId,
    service: TicketServiceDependency,
) -> TicketResponse:
    ticket = service.create_ticket(
        CreateTicketCommand(
            title=request.title,
            description=request.description,
            priority=request.priority,
            created_by_id=acting_user_id,
            assigned_to_id=request.assigned_to_id,
        )
    )
    return TicketResponse.model_validate(ticket)


@router.get("", response_model=TicketListResponse)
def list_tickets(
    service: TicketServiceDependency,
    ticket_status: Annotated[TicketStatus | None, Query(alias="status")] = None,
    priority: TicketPriority | None = None,
    assigned_to_id: uuid.UUID | None = None,
    created_by_id: uuid.UUID | None = None,
    query: Annotated[str | None, Query(alias="q", max_length=200)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> TicketListResponse:
    tickets = service.list_tickets(
        ListTicketsQuery(
            status=ticket_status,
            priority=priority,
            assigned_to_id=assigned_to_id,
            created_by_id=created_by_id,
            search=query,
            limit=limit,
            offset=offset,
        )
    )
    return TicketListResponse(
        items=[TicketResponse.model_validate(ticket) for ticket in tickets],
        limit=limit,
        offset=offset,
    )


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: uuid.UUID,
    service: TicketServiceDependency,
) -> TicketResponse:
    return TicketResponse.model_validate(service.get_ticket(ticket_id))


@router.patch("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: uuid.UUID,
    request: TicketUpdateRequest,
    service: TicketServiceDependency,
) -> TicketResponse:
    command = UpdateTicketCommand(**request.model_dump(exclude_unset=True))
    return TicketResponse.model_validate(service.update_ticket(ticket_id, command))


@router.post("/{ticket_id}/status", response_model=TicketResponse)
def transition_ticket_status(
    ticket_id: uuid.UUID,
    request: TicketStatusRequest,
    service: TicketServiceDependency,
) -> TicketResponse:
    return TicketResponse.model_validate(service.transition_status(ticket_id, request.status))


@router.get(
    "/{ticket_id}/allowed-transitions",
    response_model=AllowedTransitionsResponse,
)
def get_allowed_transitions(
    ticket_id: uuid.UUID,
    service: TicketServiceDependency,
) -> AllowedTransitionsResponse:
    ticket = service.get_ticket(ticket_id)
    allowed_statuses = service.allowed_status_transitions(ticket_id)
    return AllowedTransitionsResponse(
        current_status=ticket.status,
        allowed_statuses=sorted(allowed_statuses, key=lambda item: item.value),
    )
