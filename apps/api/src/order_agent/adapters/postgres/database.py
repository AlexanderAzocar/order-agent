from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from order_agent.config import get_settings


@lru_cache
def get_engine() -> AsyncEngine:
    return create_async_engine(
        str(get_settings().database_url),
        pool_pre_ping=True,
        # Its errors end in the log, and the values are emails and names. What Postgres
        # adds is hidden in `storage.py`.
        hide_parameters=True,
        connect_args={"connect_timeout": 5},
    )
