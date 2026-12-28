import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from order_agent.domain.users import Role
from tests.helpers import PASSWORD, add_user, sign_in

NEW_USER = {
    "email": "Luis@Example.com",
    "name": "  Luis Vega ",
    "password": PASSWORD,
    "role": "reviewer",
}


@pytest.fixture
def admin(client: TestClient, db: Session) -> str:
    """An admin, already signed in. Returns their id."""
    user = add_user(db, "admin@example.com", Role.ADMIN)
    sign_in(client, user.email)
    return str(user.id)


@pytest.mark.usefixtures("admin")
def test_a_created_user_can_sign_in(client: TestClient) -> None:
    response = client.post("/users", json=NEW_USER)

    assert response.status_code == 201
    assert response.json()["name"] == "Luis Vega"
    assert [user["email"] for user in client.get("/users").json()] == [
        "admin@example.com",
        "luis@example.com",
    ]
    sign_in(client, "luis@example.com")


@pytest.mark.usefixtures("admin")
def test_an_email_belongs_to_one_user(client: TestClient) -> None:
    client.post("/users", json=NEW_USER)

    response = client.post("/users", json=NEW_USER | {"email": "luis@example.com"})

    assert response.status_code == 409


@pytest.mark.usefixtures("admin")
def test_a_short_password_is_rejected(client: TestClient) -> None:
    response = client.post("/users", json=NEW_USER | {"password": "short"})

    assert response.status_code == 422


@pytest.mark.usefixtures("admin")
def test_a_deactivated_user_is_signed_out_at_once(
    client: TestClient, db: Session
) -> None:
    ana = add_user(db, "ana@example.com")
    ana_browser = TestClient(client.app, base_url="https://testserver")
    ana_browser.portal = client.portal  # Same event loop, separate cookies.
    sign_in(ana_browser, ana.email)

    response = client.patch(f"/users/{ana.id}", json={"is_active": False})

    assert response.json()["is_active"] is False
    assert response.json()["role"] == "reviewer"
    assert ana_browser.get("/auth/me").status_code == 401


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
    assert client.request(method, path, json=NEW_USER).status_code == 401

    add_user(db, "ana@example.com")
    sign_in(client, "ana@example.com")

    assert client.request(method, path, json=NEW_USER).status_code == 403
