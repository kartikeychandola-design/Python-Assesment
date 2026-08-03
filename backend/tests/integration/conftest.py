import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://ticket_app:test-only@localhost:5432/ticket_app_test",
)
os.environ.setdefault("APP_ENV", "test")

from app.core.config import get_settings
from app.db.base import Base
from app.db.session import close_database, get_db_session, get_engine
from app.main import app
from app.models import Comment, Ticket, User
from tests.integration.helpers import seed_user

_ = (Comment, Ticket, User)


@pytest.fixture(scope="module")
def db_engine():
    close_database()
    get_settings.cache_clear()
    engine = get_engine()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(bind=engine)
        close_database()
        get_settings.cache_clear()


@pytest.fixture(autouse=True)
def clean_tables(db_engine) -> Generator[None]:
    with db_engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
    yield


@pytest.fixture
def db_session(db_engine) -> Generator[Session]:
    factory = sessionmaker(bind=db_engine, expire_on_commit=False)
    with factory() as session:
        yield session
        session.rollback()


@pytest.fixture
def client(db_engine) -> Generator[TestClient]:
    def override_get_db_session() -> Generator[Session]:
        factory = sessionmaker(bind=db_engine, expire_on_commit=False)
        with factory() as session:
            try:
                yield session
            except Exception:
                session.rollback()
                raise

    app.dependency_overrides[get_db_session] = override_get_db_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def active_user(db_session: Session):
    return seed_user(db_session)
