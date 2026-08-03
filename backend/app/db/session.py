from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache
def get_engine() -> Engine:
    """Create the process-wide SQLAlchemy engine on first use."""

    settings = get_settings()
    return create_engine(
        settings.database_url.get_secret_value(),
        pool_pre_ping=True,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=settings.db_pool_timeout_seconds,
        pool_recycle=settings.db_pool_recycle_seconds,
    )


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    """Create the process-wide session factory on first use."""

    return sessionmaker(bind=get_engine(), expire_on_commit=False)


def get_db_session() -> Generator[Session]:
    """Provide one database session for a FastAPI request."""

    with get_session_factory()() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise


def close_database() -> None:
    """Dispose pooled connections during application shutdown."""

    if get_engine.cache_info().currsize:
        get_engine().dispose()
    get_session_factory.cache_clear()
    get_engine.cache_clear()
