from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.db.session import get_db_session
from app.main import app


class AvailableSession:
    def execute(self, _: object) -> None:
        return None


class UnavailableSession:
    def execute(self, _: object) -> None:
        raise OperationalError("SELECT 1", {}, Exception("connection failed"))


def available_session() -> AvailableSession:
    return AvailableSession()


def unavailable_session() -> UnavailableSession:
    return UnavailableSession()


def test_health_reports_running_process() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_reports_available_database() -> None:
    app.dependency_overrides[get_db_session] = available_session

    try:
        with TestClient(app) as client:
            response = client.get("/api/v1/health/ready")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_hides_database_error_details() -> None:
    app.dependency_overrides[get_db_session] = unavailable_session

    try:
        with TestClient(app) as client:
            response = client.get("/api/v1/health/ready")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is unavailable"}
    assert "connection failed" not in response.text
