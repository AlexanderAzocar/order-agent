import os
from collections.abc import Iterator
from pathlib import Path

from dotenv import dotenv_values

from tests.clerk import PUBLIC_KEY, WEB_URL, WEBHOOK_SECRET, FakeClerk

# Before any import that reads the settings, and ahead of the local .env file. Only a
# worktree has the root .env, with its own port.
os.environ["DATABASE_URL"] = (
    "postgresql+psycopg://orders:orders@localhost:"
    + (dotenv_values(Path(__file__).parents[3] / ".env").get("DB_PORT") or "5434")
    + "/api_test"
)
os.environ["WEB_URL"] = WEB_URL
os.environ["CLERK_SECRET_KEY"] = "sk_test_not_a_real_key"
os.environ["CLERK_JWT_KEY"] = PUBLIC_KEY

import httpx
import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, delete
from sqlalchemy.orm import Session

from order_agent.adapters.clerk.identities import ClerkIdentities
from order_agent.adapters.postgres.database import get_engine
from order_agent.adapters.postgres.tables import UserRow
from order_agent.config import get_settings
from order_agent.main import app
from order_agent.wiring import get_identities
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
def clerk() -> FakeClerk:
    return FakeClerk()


@pytest.fixture
def client(clerk: FakeClerk) -> Iterator[TestClient]:
    # Cached per process; each test starts from its own environment.
    for cached in (get_settings, get_engine, get_identities):
        cached.cache_clear()
    # The real adapter. Only the network under it is fake.
    identities = ClerkIdentities(
        secret_key=os.environ["CLERK_SECRET_KEY"],
        jwt_key=PUBLIC_KEY,
        webhook_secret=WEBHOOK_SECRET,
        web_url=WEB_URL,
        transport=httpx.MockTransport(clerk.answer),
    )
    app.dependency_overrides[get_identities] = lambda: identities
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
