import uuid

from sqlalchemy import CheckConstraint, inspect

from app.models import Comment, Ticket, User


def test_comment_model_has_required_append_only_fields() -> None:
    columns = Comment.__table__.columns

    assert columns.id.primary_key
    assert not columns.ticket_id.nullable
    assert not columns.message.nullable
    assert not columns.created_by_id.nullable
    assert not columns.created_at.nullable
    assert "updated_at" not in columns


def test_comment_foreign_keys_preserve_history() -> None:
    columns = Comment.__table__.columns

    ticket_foreign_key = next(iter(columns.ticket_id.foreign_keys))
    creator_foreign_key = next(iter(columns.created_by_id.foreign_keys))

    assert ticket_foreign_key.target_fullname == "tickets.id"
    assert ticket_foreign_key.ondelete == "RESTRICT"
    assert creator_foreign_key.target_fullname == "users.id"
    assert creator_foreign_key.ondelete == "RESTRICT"


def test_comment_has_chronological_ticket_index() -> None:
    index = next(iter(Comment.__table__.indexes))

    assert index.name == "ix_comments_ticket_created_id"
    assert [expression.name for expression in index.expressions] == [
        "ticket_id",
        "created_at",
        "id",
    ]


def test_comment_rejects_blank_messages_at_database_boundary() -> None:
    constraint_names = {
        constraint.name
        for constraint in Comment.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert "ck_comments_message_not_blank" in constraint_names


def test_comment_relationships_are_bidirectional_and_explicitly_loaded() -> None:
    comment_relationships = inspect(Comment).relationships
    ticket_relationships = inspect(Ticket).relationships
    user_relationships = inspect(User).relationships

    assert comment_relationships.ticket.back_populates == "comments"
    assert comment_relationships.creator.back_populates == "created_comments"
    assert comment_relationships.ticket.lazy == "raise"
    assert comment_relationships.creator.lazy == "raise"
    assert ticket_relationships.comments.back_populates == "ticket"
    assert ticket_relationships.comments.lazy == "raise"
    assert user_relationships.created_comments.back_populates == "creator"
    assert user_relationships.created_comments.lazy == "raise"


def test_comment_accepts_valid_identifiers_and_message() -> None:
    ticket_id = uuid.uuid4()
    creator_id = uuid.uuid4()
    comment = Comment(
        ticket_id=ticket_id,
        created_by_id=creator_id,
        message="I can reproduce this issue.",
    )

    assert comment.ticket_id == ticket_id
    assert comment.created_by_id == creator_id
    assert comment.message == "I can reproduce this issue."
