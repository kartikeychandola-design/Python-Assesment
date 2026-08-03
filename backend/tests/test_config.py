from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_accept_postgresql_url() -> None:
    settings = Settings(
        _env_file=None,
        database_url="postgresql+psycopg://user:password@localhost:5432/database",
    )

    assert settings.database_url.get_secret_value().startswith("postgresql+psycopg://")


def test_settings_reject_non_postgresql_url() -> None:
    with pytest.raises(ValidationError, match="DATABASE_URL must use PostgreSQL"):
        Settings(_env_file=None, database_url="sqlite:///database.db")


def test_database_url_is_masked_in_settings_representation() -> None:
    settings = Settings(
        _env_file=None,
        database_url="postgresql+psycopg://user:private-password@localhost/database",
    )

    assert "private-password" not in repr(settings)


def test_environment_variables_override_dotenv(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "APP_ENV=development\n"
        "DATABASE_URL=postgresql+psycopg://file-user:file-password@localhost/database\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("APP_ENV", "production")

    settings = Settings(_env_file=env_file)

    assert settings.app_env == "production"


def test_settings_are_immutable() -> None:
    settings = Settings(
        _env_file=None,
        database_url="postgresql+psycopg://user:password@localhost/database",
    )

    with pytest.raises(ValidationError):
        settings.log_level = "DEBUG"
