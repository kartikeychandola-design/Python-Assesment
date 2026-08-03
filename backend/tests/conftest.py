import os

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://ticket_app:test-only@localhost:5432/ticket_app_test",
)
