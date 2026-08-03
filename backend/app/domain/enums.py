from enum import StrEnum


class UserRole(StrEnum):
    """Supported internal user roles."""

    REQUESTER = "requester"
    AGENT = "agent"
    ADMIN = "admin"
