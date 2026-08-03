from types import MappingProxyType
from typing import Final

from app.domain.enums import TicketStatus
from app.domain.exceptions import InvalidStatusTransitionError

ALLOWED_STATUS_TRANSITIONS: Final = MappingProxyType(
    {
        TicketStatus.OPEN: frozenset(
            {
                TicketStatus.IN_PROGRESS,
                TicketStatus.CANCELLED,
            }
        ),
        TicketStatus.IN_PROGRESS: frozenset(
            {
                TicketStatus.RESOLVED,
                TicketStatus.CANCELLED,
            }
        ),
        TicketStatus.RESOLVED: frozenset({TicketStatus.CLOSED}),
        TicketStatus.CLOSED: frozenset(),
        TicketStatus.CANCELLED: frozenset(),
    }
)

if frozenset(ALLOWED_STATUS_TRANSITIONS) != frozenset(TicketStatus):
    missing = frozenset(TicketStatus) - frozenset(ALLOWED_STATUS_TRANSITIONS)
    unexpected = frozenset(ALLOWED_STATUS_TRANSITIONS) - frozenset(TicketStatus)
    raise RuntimeError(
        "Ticket status transition map must define every TicketStatus exactly once: "
        f"missing={sorted(status.value for status in missing)} "
        f"unexpected={sorted(status.value for status in unexpected)}"
    )


class TicketStatusMachine:
    """Pure ticket lifecycle policy independent of HTTP and persistence."""

    def allowed_from(self, current_status: TicketStatus) -> frozenset[TicketStatus]:
        self._require_status(current_status, field="current_status")
        return ALLOWED_STATUS_TRANSITIONS[current_status]

    def can_transition(
        self,
        current_status: TicketStatus,
        requested_status: TicketStatus,
    ) -> bool:
        return requested_status in self.allowed_from(current_status)

    def transition(
        self,
        current_status: TicketStatus,
        requested_status: TicketStatus,
    ) -> TicketStatus:
        """Return the next status, or raise when the move is not allowed."""

        self._require_status(requested_status, field="requested_status")
        allowed_statuses = self.allowed_from(current_status)
        if requested_status not in allowed_statuses:
            raise InvalidStatusTransitionError(
                current_status=current_status,
                requested_status=requested_status,
                allowed_statuses=allowed_statuses,
            )
        return requested_status

    @staticmethod
    def _require_status(value: object, *, field: str) -> TicketStatus:
        if not isinstance(value, TicketStatus):
            raise TypeError(f"{field} must be a TicketStatus")
        return value


DEFAULT_TICKET_STATUS_MACHINE = TicketStatusMachine()
