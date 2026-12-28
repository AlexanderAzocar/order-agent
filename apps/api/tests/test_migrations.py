import pytest
from alembic import command
from sqlalchemy import select
from sqlalchemy.orm import Session

from order_agent.adapters.postgres.database import get_engine
from order_agent.adapters.postgres.tables import UserRow
from order_agent.config import get_settings
from tests.helpers import ALEMBIC, add_user


@pytest.mark.usefixtures("engine")
def test_every_model_change_has_its_migration() -> None:
    # Another test may have left an engine that points elsewhere.
    get_settings.cache_clear()
    get_engine.cache_clear()

    command.check(ALEMBIC)


def test_the_last_migration_can_be_undone_with_users(db: Session) -> None:
    get_settings.cache_clear()
    get_engine.cache_clear()
    add_user(db, "ana@example.com", identity_id="user_of_ana")

    command.downgrade(ALEMBIC, "-1")
    command.upgrade(ALEMBIC, "head")

    assert db.scalars(select(UserRow.email)).all() == ["ana@example.com"]
