"""Create the demo admin for local development: python -m order_agent.seed"""

import asyncio

from order_agent.application.users import create_user
from order_agent.domain.users import Role
from order_agent.wiring import close_connections, open_storage

EMAIL = "demo@example.com"
PASSWORD = "order-agent-demo"  # noqa: S105  # published in the README


async def main() -> None:
    async with open_storage() as storage:
        if await storage.users.find_by_email(EMAIL) is None:
            await create_user(
                storage,
                email=EMAIL,
                name="Demo Admin",
                password=PASSWORD,
                role=Role.ADMIN,
            )
    await close_connections()
    print(f"Sign in with {EMAIL} / {PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
