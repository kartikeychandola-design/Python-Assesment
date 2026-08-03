from enum import StrEnum


class UserRole(StrEnum):
    """Supported internal user roles."""

    REQUESTER = "requester"
    AGENT = "agent"
    ADMIN = "admin"


class TicketPriority(StrEnum):
    """Supported ticket urgency levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TicketStatus(StrEnum):
    """Supported ticket lifecycle states."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    CANCELLED = "cancelled"
