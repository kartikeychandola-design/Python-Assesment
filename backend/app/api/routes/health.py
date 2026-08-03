from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import get_db_session

router = APIRouter(prefix="/health", tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok"]


@router.get("", response_model=HealthResponse)
def health() -> HealthResponse:
    """Report that the API process is running."""

    return HealthResponse(status="ok")


@router.get("/ready", response_model=HealthResponse)
def readiness(
    session: Annotated[Session, Depends(get_db_session)],
) -> HealthResponse:
    """Report whether the API can reach PostgreSQL."""

    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        ) from error
    return HealthResponse(status="ok")
