import os
from collections.abc import Iterator
from pathlib import Path

from dotenv import dotenv_values

# Before any import that reads the settings, and ahead of the local .env file. Only a
# worktree has the root .env, with its own port.
os.environ["DATABASE_URL"] = (
    "postgresql+psycopg://orders:orders@localhost:"
    + (dotenv_values(Path(__file__).parents[3] / ".env").get("DB_PORT") or "5434")
    + "/api_test"
)
os.environ["COOKIE_SECURE"] = "true"

import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, delete
from sqlalchemy.orm import Session

from order_agent.adapters.postgres.database import get_engine
from order_agent.adapters.postgres.tables import UserRow
from order_agent.config import get_settings
from order_agent.main import app
from tests.helpers import ALEMBIC


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    command.upgrade(ALEMBIC, "head")
    engine = create_engine(os.environ["DATABASE_URL"])
    yield engine
    engine.dispose()


@pytest.fixture
def db(engine: Engine) -> Iterator[Session]:
    """A clean database, and a session to prepare or inspect it."""
    with Session(engine) as session:
        session.execute(delete(UserRow))
        session.commit()
        yield session


@pytest.fixture
def client() -> Iterator[TestClient]:
    # Both are cached per process; each test starts from its own environment.
    get_settings.cache_clear()
    get_engine.cache_clear()
    # HTTPS, because the session cookie is Secure.
    with TestClient(app, base_url="https://testserver") as test_client:
        yield test_client
