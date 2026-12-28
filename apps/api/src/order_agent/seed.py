"""Create the demo admin for local development: python -m order_agent.seed"""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from order_agent.db import get_engine
from order_agent.models import Role, User
from order_agent.security import hash_password

EMAIL = "demo@example.com"
PASSWORD = "order-agent-demo"  # noqa: S105  # published in the README


async def main() -> None:
    async with AsyncSession(get_engine()) as session:
        if await session.scalar(select(User).where(User.email == EMAIL)) is None:
            session.add(
                User(
                    email=EMAIL,
                    name="Demo Admin",
                    role=Role.ADMIN,
                    password_hash=await hash_password(PASSWORD),
                )
            )
            await session.commit()
    await get_engine().dispose()
    print(f"Sign in with {EMAIL} / {PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
