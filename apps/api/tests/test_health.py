import pytest
from fastapi.testclient import TestClient


@pytest.mark.usefixtures("engine")
def test_healthy_when_the_database_answers(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    version = client.get("/openapi.json").json()["info"]["version"]
    assert response.json() == {"status": "ok", "version": version}


@pytest.mark.usefixtures("unreachable_database")
def test_unavailable_when_the_database_is_down(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
