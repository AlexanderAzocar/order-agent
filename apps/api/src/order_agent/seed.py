"""Create the demo admin for local development: python -m order_agent.seed"""

import asyncio

from order_agent.config import get_settings
from order_agent.domain.users import Role, User
from order_agent.wiring import close_connections, get_identities, open_storage

# Clerk never writes to a `+clerk_test` address, and its codes are always 424242.
EMAIL = "demo+clerk_test@example.com"
PASSWORD = "order-agent-demo"  # noqa: S105  # published in the README


async def main() -> None:
    # Anyone can read this password, so it must never open a real site.
    if not get_settings().clerk_secret_key.get_secret_value().startswith("sk_test_"):
        raise SystemExit(
            "The demo user needs the development keys of a Clerk application. Write"
            " them in apps/api/.env and apps/web/.env, and run this again."
        )

    identity_id = await get_identities().create_account(EMAIL, PASSWORD)
    async with open_storage() as storage:
        user = await storage.users.find_by_email(EMAIL)
        if user is None:
            user = User(email=EMAIL, name="Demo Admin", role=Role.ADMIN)
            await storage.users.add(user)
        # Not `link`: after changing to another Clerk application, it is a new account.
        user.identity_id = identity_id
        user.is_active = True
        await storage.users.update(user)
        await storage.commit()
    await close_connections()
    print(f"Sign in with {EMAIL} / {PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
