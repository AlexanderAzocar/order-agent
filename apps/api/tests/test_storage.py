import asyncio
from traceback import format_exception

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from order_agent.domain.errors import ConflictError
from order_agent.domain.users import Role, User
from order_agent.wiring import open_storage
from tests.helpers import add_user


async def add(user: User) -> None:
    async with open_storage() as storage:
        await storage.users.add(user)


async def change_email(email: str, new_email: str) -> None:
    async with open_storage() as storage:
        user = await storage.users.find_by_email(email)
        assert user is not None
        user.email = new_email
        await storage.users.update(user)


def test_nobody_changes_to_an_email_that_is_taken(db: Session) -> None:
    add_user(db, "ana@example.com")
    add_user(db, "luis@example.com")

    with pytest.raises(ConflictError, match="already uses this email"):
        asyncio.run(change_email("ana@example.com", "luis@example.com"))


def test_only_a_taken_email_is_reported_as_taken(db: Session) -> None:
    ana = add_user(db, "ana@example.com")
    same_id = User(id=ana.id, email="new@example.com", name="New", role=Role.REVIEWER)

    with pytest.raises(IntegrityError, match="pk_users"):
        asyncio.run(add(same_id))


def test_an_error_does_not_show_the_data_of_the_query(db: Session) -> None:
    ana = add_user(db, "ana@example.com")
    same_id = User(id=ana.id, email="new@example.com", name="New", role=Role.REVIEWER)

    with pytest.raises(IntegrityError) as caught:
        asyncio.run(add(same_id))

    trace = "".join(format_exception(caught.value))
    assert "pk_users" in trace
    assert "new@example.com" not in trace  # From the parameters.
    assert str(ana.id) not in trace  # From the detail Postgres adds.
