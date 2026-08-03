from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm.exc import StaleDataError

from app.domain.exceptions import (
    InvalidStatusTransitionError,
    InvalidTicketDataError,
    TicketNotFoundError,
    UserUnavailableError,
)


def register_exception_handlers(application: FastAPI) -> None:
    """Map framework-independent failures to a stable HTTP error contract."""

    application.add_exception_handler(TicketNotFoundError, _ticket_not_found)
    application.add_exception_handler(UserUnavailableError, _user_unavailable)
    application.add_exception_handler(InvalidTicketDataError, _invalid_ticket_data)
    application.add_exception_handler(InvalidStatusTransitionError, _invalid_transition)
    application.add_exception_handler(StaleDataError, _concurrent_update)


def _ticket_not_found(_: Request, error: Exception) -> JSONResponse:
    domain_error = _as_error(error, TicketNotFoundError)
    return _error_response(
        status.HTTP_404_NOT_FOUND,
        "ticket_not_found",
        str(domain_error),
        ticket_id=str(domain_error.ticket_id),
    )


def _user_unavailable(_: Request, error: Exception) -> JSONResponse:
    domain_error = _as_error(error, UserUnavailableError)
    return _error_response(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "user_unavailable",
        str(domain_error),
        user_id=str(domain_error.user_id),
        reason=domain_error.reason,
    )


def _invalid_ticket_data(_: Request, error: Exception) -> JSONResponse:
    domain_error = _as_error(error, InvalidTicketDataError)
    return _error_response(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "invalid_ticket_data",
        str(domain_error),
        field=domain_error.field,
    )


def _invalid_transition(_: Request, error: Exception) -> JSONResponse:
    domain_error = _as_error(error, InvalidStatusTransitionError)
    return _error_response(
        status.HTTP_409_CONFLICT,
        "invalid_status_transition",
        str(domain_error),
        current_status=domain_error.current_status.value,
        requested_status=domain_error.requested_status.value,
        allowed_statuses=sorted(status.value for status in domain_error.allowed_statuses),
    )


def _concurrent_update(_: Request, error: Exception) -> JSONResponse:
    _as_error(error, StaleDataError)
    return _error_response(
        status.HTTP_409_CONFLICT,
        "concurrent_ticket_update",
        "The ticket changed during this request; refresh and try again",
    )


def _error_response(
    status_code: int,
    code: str,
    message: str,
    **context: str | list[str],
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "detail": {
                "code": code,
                "message": message,
                **context,
            }
        },
    )


def _as_error[ErrorType: Exception](
    error: Exception,
    expected_type: type[ErrorType],
) -> ErrorType:
    if not isinstance(error, expected_type):
        raise TypeError(f"Expected {expected_type.__name__}") from error
    return error
