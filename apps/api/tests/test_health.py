import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def unreachable_database(monkeypatch: pytest.MonkeyPatch) -> None:
    # Port 1 refuses the connection at once, so the test does not wait.
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://x:x@localhost:1/x")


@pytest.mark.usefixtures("engine")
def test_healthy_when_the_database_answers(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.usefixtures("unreachable_database")
def test_unavailable_when_the_database_is_down(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
