import asyncio
from pathlib import Path
from uuid import uuid7

from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from order_agent.adapters.postgres.tables import UserRow
from order_agent.application.security import hash_password
from order_agent.domain.users import Role

PASSWORD = "a-long-enough-password"
ALEMBIC = Config(Path(__file__).parents[1] / "alembic.ini")


def add_user(
    db: Session, email: str, role: Role = Role.REVIEWER, *, is_active: bool = True
) -> UserRow:
    user = UserRow(
        id=uuid7(),
        email=email,
        name=email.split("@")[0].title(),
        role=role,
        is_active=is_active,
        password_hash=asyncio.run(hash_password(PASSWORD)),
    )
    db.add(user)
    db.commit()
    return user


def sign_in(client: TestClient, email: str) -> None:
    response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    assert response.status_code == 200
