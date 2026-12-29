import io
import json
import logging
from collections.abc import Callable, Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from order_agent.adapters.clerk.identities import ClerkIdentities
from order_agent.adapters.postgres.storage import PostgresUsers
from order_agent.domain.users import Role, User
from order_agent.logs import configure_logs
from tests.clerk import FakeClerk
from tests.helpers import add_user, signed_in

type Logs = Callable[[], list[dict[str, Any]]]


@pytest.fixture
def logs() -> Iterator[Logs]:
    """Every line written during the test, as it leaves the API."""
    root = logging.getLogger()
    before = root.handlers[:]
    output = io.StringIO()
    configure_logs(output)
    yield lambda: [json.loads(line) for line in output.getvalue().splitlines()]
    root.handlers = before


@pytest.fixture
def admin(client: TestClient, db: Session) -> str:
    user = add_user(db, "admin@example.com", Role.ADMIN, identity_id="user_admin")
    client.headers.update(signed_in("user_admin"))
    return str(user.id)


def test_a_rule_that_says_no_is_not_a_failure(
    client: TestClient, admin: str, logs: Logs
) -> None:
    client.patch(f"/users/{admin}", json={"is_active": False})

    [line] = logs()
    assert (line["level"], line["layer"]) == ("info", "domain")
    assert line["event"] == "You cannot change your own access"
    assert "exception" not in line


@pytest.mark.usefixtures("admin")
def test_a_failure_of_clerk_is_logged_once_with_its_cause(
    client: TestClient, clerk: FakeClerk, logs: Logs
) -> None:
    clerk.is_down = True
    invited = {"email": "luis@example.com", "name": "Luis", "role": "reviewer"}

    response = client.post("/users", json=invited)

    [line] = logs()
    assert (line["level"], line["layer"]) == ("error", "adapters.clerk")
    assert "ConnectError: Clerk is down" in line["exception"]
    assert "Clerk is down" not in response.text


@pytest.mark.usefixtures("unreachable_database")
def test_a_failure_of_postgres_is_logged_once_with_its_cause(
    client: TestClient, logs: Logs
) -> None:
    response = client.get("/auth/me", headers=signed_in("user_of_ana"))

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
    [line] = logs()
    assert (line["level"], line["layer"]) == ("error", "adapters.postgres")
    assert "OperationalError" in line["exception"]
    assert "user_of_ana" not in line["exception"]


def test_a_missing_setting_says_which_one_only_in_the_log(
    client: TestClient,
    identities: ClerkIdentities,
    monkeypatch: pytest.MonkeyPatch,
    logs: Logs,
) -> None:
    monkeypatch.setattr(identities, "_webhook_secret", "")

    response = client.post("/webhooks/accounts", content="{}")

    assert response.status_code == 503
    assert "CLERK_WEBHOOK_SIGNING_SECRET" not in response.text
    [line] = logs()
    assert "CLERK_WEBHOOK_SIGNING_SECRET is empty" in line["exception"]


def test_a_request_can_be_followed_by_its_id(client: TestClient, logs: Logs) -> None:
    answers = [client.get("/auth/me").headers["X-Request-ID"] for _ in range(2)]

    assert answers[0] != answers[1]
    assert [line["request_id"] for line in logs()] == answers


@pytest.mark.usefixtures("admin")
def test_an_unexpected_error_is_left_for_uvicorn_to_log(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, logs: Logs
) -> None:
    async def broken(_: PostgresUsers) -> list[User]:
        raise RuntimeError("A bug")

    monkeypatch.setattr(PostgresUsers, "list_all", broken)
    with pytest.raises(RuntimeError) as caught:
        client.get("/users")
    assert logs() == []

    logging.getLogger("uvicorn.error").error("It broke", exc_info=caught.value)

    [line] = logs()
    assert (line["level"], line["layer"]) == ("error", "application")
    assert "RuntimeError: A bug" in line["exception"]


def test_uvicorn_can_still_run_without_its_access_log(
    monkeypatch: pytest.MonkeyPatch, logs: Logs
) -> None:
    access = logging.getLogger("uvicorn.access")
    monkeypatch.setattr(access, "handlers", [])
    monkeypatch.setattr(access, "propagate", False)  # What `--no-access-log` does.

    configure_logs()

    assert not access.hasHandlers()
