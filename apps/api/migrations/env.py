import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection

from order_agent import models  # noqa: F401  # registers the tables in Base
from order_agent.db import Base, get_engine

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)


def run(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


async def main() -> None:
    engine = get_engine()
    async with engine.connect() as connection:
        await connection.run_sync(run)
    await engine.dispose()


if context.is_offline_mode():
    raise SystemExit("Offline mode is not supported: run against a database.")

asyncio.run(main())
