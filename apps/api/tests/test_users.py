import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from order_agent.domain.users import Role
from tests.clerk import WEB_URL, FakeClerk
from tests.helpers import add_user, signed_in

INVITED = {"email": "Luis@Example.com", "name": "  Luis Vega ", "role": "reviewer"}


@pytest.fixture
def admin(client: TestClient, db: Session) -> str:
    """An admin, already signed in. Returns their id."""
    user = add_user(db, "admin@example.com", Role.ADMIN, identity_id="user_admin")
    client.headers.update(signed_in("user_admin"))
    return str(user.id)


@pytest.mark.usefixtures("admin")
def test_an_invited_user_can_sign_in(client: TestClient, clerk: FakeClerk) -> None:
    response = client.post("/users", json=INVITED)

    assert response.status_code == 201
    assert response.json()["name"] == "Luis Vega"
    assert [user["email"] for user in client.get("/users").json()] == [
        "admin@example.com",
        "luis@example.com",
    ]
    [invitation] = clerk.invitations
    assert invitation["email_address"] == "luis@example.com"
    assert invitation["redirect_url"] == f"{WEB_URL}/join"

    luis = clerk.add_account("luis@example.com")
    assert client.get("/auth/me", headers=signed_in(luis)).json()["role"] == "reviewer"


@pytest.mark.usefixtures("admin")
def test_an_email_belongs_to_one_user(
    client: TestClient, clerk: FakeClerk, db: Session
) -> None:
    add_user(db, "luis@example.com", identity_id="user_of_luis")

    response = client.post("/users", json=INVITED)

    assert response.status_code == 409
    assert clerk.invitations == []


@pytest.mark.usefixtures("admin")
def test_an_invitation_can_be_sent_again(client: TestClient, clerk: FakeClerk) -> None:
    first = client.post("/users", json=INVITED).json()

    again = client.post("/users", json=INVITED | {"role": "admin"}).json()

    assert again == first | {"role": "admin"}
    assert len(clerk.invitations) == 2


@pytest.mark.usefixtures("admin")
def test_nobody_is_added_when_the_invitation_fails(
    client: TestClient, clerk: FakeClerk
) -> None:
    clerk.is_down = True

    assert client.post("/users", json=INVITED).status_code == 503
    assert len(client.get("/users").json()) == 1


@pytest.mark.usefixtures("admin")
def test_says_why_clerk_refuses_an_email(client: TestClient, clerk: FakeClerk) -> None:
    clerk.refuses_invitations = True

    response = client.post("/users", json=INVITED)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email address must be a valid email address."
    assert len(client.get("/users").json()) == 1


@pytest.mark.usefixtures("admin")
def test_a_deactivated_user_loses_access_at_once(
    client: TestClient, db: Session
) -> None:
    ana = add_user(db, "ana@example.com", identity_id="user_of_ana")
    assert client.get("/auth/me", headers=signed_in("user_of_ana")).status_code == 200

    response = client.patch(f"/users/{ana.id}", json={"is_active": False})

    assert response.json()["is_active"] is False
    assert response.json()["role"] == "reviewer"
    assert client.get("/auth/me", headers=signed_in("user_of_ana")).status_code == 403


@pytest.mark.parametrize("change", [{"role": "reviewer"}, {"is_active": False}])
def test_an_admin_cannot_lock_themselves_out(
    client: TestClient, admin: str, change: dict[str, object]
) -> None:
    assert client.patch(f"/users/{admin}", json=change).status_code == 409


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/users"),
        ("POST", "/users"),
        ("PATCH", "/users/00000000-0000-0000-0000-000000000000"),
    ],
)
def test_only_an_admin_manages_users(
    client: TestClient, db: Session, method: str, path: str
) -> None:
    assert client.request(method, path, json=INVITED).status_code == 401

    add_user(db, "ana@example.com", identity_id="user_of_ana")
    headers = signed_in("user_of_ana")

    assert (
        client.request(method, path, json=INVITED, headers=headers).status_code == 403
    )
