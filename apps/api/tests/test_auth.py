from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from order_agent.adapters.postgres.tables import SessionRow
from tests.helpers import PASSWORD, add_user, sign_in


def test_login_opens_a_session(client: TestClient, db: Session) -> None:
    add_user(db, "ana@example.com")

    response = client.post(
        "/auth/login", json={"email": "Ana@Example.com", "password": PASSWORD}
    )

    assert response.status_code == 200
    assert "password_hash" not in response.json()
    cookie = response.headers["set-cookie"]
    assert all(flag in cookie for flag in ("HttpOnly", "Secure", "SameSite=lax"))
    assert client.get("/auth/me").json()["email"] == "ana@example.com"


def test_the_database_never_stores_the_token(client: TestClient, db: Session) -> None:
    add_user(db, "ana@example.com")
    sign_in(client, "ana@example.com")

    stored = db.scalars(select(SessionRow.token_hash)).one()

    assert stored != client.cookies["session"]


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("ana@example.com", "not-the-password"),
        ("nobody@example.com", PASSWORD),
        ("former@example.com", PASSWORD),
    ],
    ids=["wrong password", "unknown email", "deactivated user"],
)
def test_every_failed_login_looks_the_same(
    client: TestClient, db: Session, email: str, password: str
) -> None:
    add_user(db, "ana@example.com")
    add_user(db, "former@example.com", is_active=False)

    response = client.post("/auth/login", json={"email": email, "password": password})

    assert response.status_code == 401
    assert response.json() == {"detail": "Wrong email or password"}
    assert "set-cookie" not in response.headers


def test_logout_closes_the_session_on_the_server(
    client: TestClient, db: Session
) -> None:
    add_user(db, "ana@example.com")
    sign_in(client, "ana@example.com")
    token = client.cookies["session"]

    assert client.post("/auth/logout").status_code == 204

    client.cookies.set("session", token)
    assert client.get("/auth/me").status_code == 401


def test_an_expired_session_does_not_count(client: TestClient, db: Session) -> None:
    add_user(db, "ana@example.com")
    sign_in(client, "ana@example.com")
    db.execute(
        update(SessionRow).values(expires_at=datetime.now(UTC) - timedelta(seconds=1))
    )
    db.commit()

    assert client.get("/auth/me").status_code == 401
