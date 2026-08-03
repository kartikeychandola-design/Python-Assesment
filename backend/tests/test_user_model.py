from sqlalchemy import CheckConstraint
from sqlalchemy.dialects import postgresql

from app.domain.enums import UserRole
from app.models.user import User


def test_user_model_has_expected_required_fields() -> None:
    columns = User.__table__.columns

    assert columns.id.primary_key
    assert not columns.name.nullable
    assert columns.name.type.length == 150
    assert not columns.email.nullable
    assert columns.email.type.length == 320
    assert not columns.role.nullable
    assert columns.role.type.enums == ["requester", "agent", "admin"]
    assert not columns.is_active.nullable
    assert not columns.created_at.nullable
    assert not columns.updated_at.nullable


def test_user_email_index_is_case_insensitive_and_unique() -> None:
    email_index = next(
        index for index in User.__table__.indexes if index.name == "uq_users_email_lower"
    )
    expression = str(email_index.expressions[0].compile(dialect=postgresql.dialect()))

    assert email_index.unique
    assert expression == "lower(users.email)"


def test_user_model_has_named_content_constraints() -> None:
    constraint_names = {
        constraint.name
        for constraint in User.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert "ck_users_name_not_blank" in constraint_names
    assert "ck_users_email_trimmed_not_blank" in constraint_names
    assert "ck_users_user_role" in constraint_names


def test_user_accepts_domain_role() -> None:
    user = User(
        name="Support Agent",
        email="agent@example.com",
        role=UserRole.AGENT,
    )

    assert user.role is UserRole.AGENT
