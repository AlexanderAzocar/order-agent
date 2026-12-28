from pathlib import Path
from uuid import uuid7

from alembic.config import Config
from sqlalchemy.orm import Session

from order_agent.adapters.postgres.tables import UserRow
from order_agent.domain.users import Role
from tests.clerk import session_token

ALEMBIC = Config(Path(__file__).parents[1] / "alembic.ini")


def add_user(
    db: Session,
    email: str,
    role: Role = Role.REVIEWER,
    *,
    is_active: bool = True,
    identity_id: str | None = None,
) -> UserRow:
    """Someone already invited. With an `identity_id`, they have signed in before."""
    user = UserRow(
        id=uuid7(),
        email=email,
        name=email.split("@")[0].title(),
        role=role,
        is_active=is_active,
        identity_id=identity_id,
    )
    db.add(user)
    db.commit()
    return user


def signed_in(identity_id: str) -> dict[str, str]:
    """The header the web adds for the person using it."""
    return {"Authorization": f"Bearer {session_token(identity_id)}"}
