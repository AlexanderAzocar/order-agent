import pytest
from alembic import command

from order_agent.adapters.postgres.database import get_engine
from order_agent.config import get_settings
from tests.helpers import ALEMBIC


@pytest.mark.usefixtures("engine")
def test_every_model_change_has_its_migration() -> None:
    # Another test may have left an engine that points elsewhere.
    get_settings.cache_clear()
    get_engine.cache_clear()

    command.check(ALEMBIC)
