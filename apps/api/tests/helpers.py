import asyncio

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from order_agent.models import Role, User
from order_agent.security import hash_password

PASSWORD = "a-long-enough-password"


def add_user(
    db: Session, email: str, role: Role = Role.REVIEWER, *, is_active: bool = True
) -> User:
    user = User(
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
