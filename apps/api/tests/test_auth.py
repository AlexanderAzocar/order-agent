from datetime import timedelta

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.clerk import FakeClerk, session_token
from tests.helpers import add_user, signed_in


def test_an_invited_person_gets_in_with_their_email(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    add_user(db, "ana@example.com")
    ana = clerk.add_account("Ana@Example.com")

    response = client.get("/auth/me", headers=signed_in(ana))

    assert response.status_code == 200
    assert response.json()["email"] == "ana@example.com"
    assert "identity_id" not in response.json()


def test_clerk_is_only_asked_the_first_time(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    add_user(db, "ana@example.com")
    ana = clerk.add_account("ana@example.com")
    client.get("/auth/me", headers=signed_in(ana))
    assert clerk.calls == 1

    clerk.is_down = True

    assert client.get("/auth/me", headers=signed_in(ana)).status_code == 200


def test_an_account_without_an_invitation_has_no_access(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    add_user(db, "ana@example.com")
    stranger = clerk.add_account("stranger@example.com")

    assert client.get("/auth/me", headers=signed_in(stranger)).status_code == 403


def test_an_email_must_be_verified(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    add_user(db, "ana@example.com")
    impostor = clerk.add_account("ana@example.com", verified=False)

    assert client.get("/auth/me", headers=signed_in(impostor)).status_code == 403


def test_a_second_account_does_not_inherit_the_access(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    add_user(db, "ana@example.com", identity_id="user_of_ana")
    other = clerk.add_account("ana@example.com")

    assert client.get("/auth/me", headers=signed_in(other)).status_code == 403
    assert client.get("/auth/me", headers=signed_in("user_of_ana")).status_code == 200


def test_a_deleted_account_has_no_access(client: TestClient, db: Session) -> None:
    add_user(db, "ana@example.com")

    assert client.get("/auth/me", headers=signed_in("user_gone")).status_code == 403


@pytest.mark.parametrize(
    "token",
    [
        None,
        "not-a-token",
        session_token("user_of_ana", lasts=timedelta(minutes=-1)),
        session_token("user_of_ana", site="https://another-site.test"),
        session_token("user_of_ana", key=rsa.generate_private_key(65537, 2048)),
    ],
    ids=["missing", "malformed", "expired", "from another site", "forged"],
)
def test_only_a_valid_session_counts(
    client: TestClient, db: Session, token: str | None
) -> None:
    add_user(db, "ana@example.com", identity_id="user_of_ana")

    headers = {"Authorization": f"Bearer {token}"} if token else {}

    assert client.get("/auth/me", headers=headers).status_code == 401


def test_says_so_when_clerk_does_not_answer(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    add_user(db, "ana@example.com")
    ana = clerk.add_account("ana@example.com")
    clerk.is_down = True

    assert client.get("/auth/me", headers=signed_in(ana)).status_code == 503
