import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from order_agent.adapters.clerk.identities import ClerkIdentities
from order_agent.domain.users import Role
from order_agent.main import app
from order_agent.wiring import get_identities
from tests.clerk import WEB_URL, FakeClerk, signed_notice
from tests.helpers import add_user, signed_in

URL = "/webhooks/accounts"


def test_a_new_email_reaches_our_users(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    ana = clerk.add_account("ana@example.com")
    user = add_user(db, "ana@example.com", identity_id=ana)
    clerk.change_email(ana, "Ana.Ruiz@example.com")

    for _ in range(2):  # Clerk may send the same notice twice.
        response = client.post(URL, **signed_notice("user.updated", ana))
        assert response.status_code == 204

    db.refresh(user)
    assert user.email == "ana.ruiz@example.com"


def test_an_email_of_another_user_is_not_taken(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    ana = clerk.add_account("ana@example.com")
    user = add_user(db, "ana@example.com", identity_id=ana)
    add_user(db, "luis@example.com")
    clerk.change_email(ana, "luis@example.com")

    response = client.post(URL, **signed_notice("user.updated", ana))

    assert response.status_code == 204  # Trying again would change nothing.
    db.refresh(user)
    assert user.email == "ana@example.com"


def test_after_deleting_their_account_they_need_a_new_invitation(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    add_user(db, "admin@example.com", Role.ADMIN, identity_id="user_admin")
    add_user(db, "ana@example.com", identity_id="user_of_ana")

    response = client.post(URL, **signed_notice("user.deleted", "user_of_ana"))
    late = client.post(URL, **signed_notice("user.updated", "user_of_ana"))

    assert (response.status_code, late.status_code) == (204, 204)
    ana = signed_in(clerk.add_account("ana@example.com"))
    assert client.get("/auth/me", headers=ana).status_code == 403

    client.post(
        "/users",
        json={"email": "ana@example.com", "name": "Ana", "role": "reviewer"},
        headers=signed_in("user_admin"),
    )
    assert client.get("/auth/me", headers=ana).status_code == 200


@pytest.mark.parametrize("event", ["user.created", "session.created"])
def test_other_notices_change_nothing(client: TestClient, event: str) -> None:
    assert client.post(URL, **signed_notice(event, "user_1")).status_code == 204


def test_only_clerk_can_send_a_notice(client: TestClient, db: Session) -> None:
    add_user(db, "ana@example.com", identity_id="user_of_ana")
    another_secret = "whsec_Zm9yZ2Vk"  # Invented.
    forged = signed_notice("user.deleted", "user_of_ana", secret=another_secret)
    changed = signed_notice("user.deleted", "someone_else")
    changed["content"] = changed["content"].replace("someone_else", "user_of_ana")

    for notice in (forged, changed, {"content": forged["content"]}):
        assert client.post(URL, **notice).status_code == 401
    assert client.get("/auth/me", headers=signed_in("user_of_ana")).status_code == 200


def test_no_notice_is_believed_without_the_secret(
    client: TestClient, db: Session
) -> None:
    add_user(db, "ana@example.com", identity_id="user_of_ana")
    without_secret = ClerkIdentities(secret_key="sk_test_invented", web_url=WEB_URL)
    works = app.dependency_overrides[get_identities]

    app.dependency_overrides[get_identities] = lambda: without_secret
    response = client.post(URL, **signed_notice("user.deleted", "user_of_ana"))
    app.dependency_overrides[get_identities] = works

    assert response.status_code == 503  # Clerk sends it again later.
    assert client.get("/auth/me", headers=signed_in("user_of_ana")).status_code == 200
