import asyncio

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from order_agent import make_admin
from order_agent.adapters.clerk.identities import ClerkIdentities
from order_agent.adapters.postgres.tables import UserRow
from order_agent.domain.users import Role
from tests.clerk import FakeClerk
from tests.helpers import add_user


@pytest.fixture(autouse=True)
def _with_fake_clerk(
    identities: ClerkIdentities, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(make_admin, "get_identities", lambda: identities)


def run(email: str = "Ana@Example.com") -> None:
    asyncio.run(make_admin.main(email, "Ana"))


def test_the_first_admin_is_invited(db: Session, clerk: FakeClerk) -> None:
    run()

    ana = db.scalars(select(UserRow)).one()
    assert (ana.email, ana.role, ana.is_active) == ("ana@example.com", "admin", True)
    [invitation] = clerk.invitations
    assert invitation["email_address"] == "ana@example.com"


def test_someone_with_an_account_becomes_admin_at_once(
    db: Session, clerk: FakeClerk
) -> None:
    ana = add_user(db, "ana@example.com", is_active=False, identity_id="user_of_ana")

    run()

    db.refresh(ana)
    assert (ana.role, ana.is_active) == (Role.ADMIN, True)
    assert clerk.invitations == []


def test_says_what_is_wrong(db: Session, clerk: FakeClerk) -> None:
    with pytest.raises(SystemExit, match="valid email"):
        run("not-an-email")

    clerk.is_down = True
    with pytest.raises(SystemExit, match="not available"):
        run()
    assert db.scalars(select(UserRow)).all() == []
