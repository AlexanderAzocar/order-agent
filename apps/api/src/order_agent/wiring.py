"""The only place that picks which adapter is plugged into each port."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession

from order_agent.adapters.clerk.identities import ClerkIdentities
from order_agent.adapters.postgres.database import get_engine
from order_agent.adapters.postgres.storage import PostgresStorage, postgres_failures
from order_agent.application.ports import Storage
from order_agent.config import get_settings


@asynccontextmanager
async def open_storage() -> AsyncIterator[Storage]:
    with postgres_failures():
        async with AsyncSession(get_engine()) as session:
            yield PostgresStorage(session)


@lru_cache
def get_identities() -> ClerkIdentities:
    settings = get_settings()
    return ClerkIdentities(
        secret_key=settings.clerk_secret_key.get_secret_value(),
        jwt_key=settings.clerk_jwt_key,
        webhook_secret=settings.clerk_webhook_signing_secret.get_secret_value(),
        web_url=settings.web_url.rstrip("/"),
    )


async def close_connections() -> None:
    await get_identities().close()
    await get_engine().dispose()
