"""The only place that picks which adapter is plugged into each port."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession

from order_agent.adapters.postgres.database import get_engine
from order_agent.adapters.postgres.storage import PostgresStorage
from order_agent.application.ports import Storage


@asynccontextmanager
async def open_storage() -> AsyncIterator[Storage]:
    async with AsyncSession(get_engine()) as session:
        yield PostgresStorage(session)


async def close_connections() -> None:
    await get_engine().dispose()
