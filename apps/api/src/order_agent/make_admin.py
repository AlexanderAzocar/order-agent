"""Give someone admin access from the server: python -m order_agent.make_admin

For the first admin of a site, or when none is left to invite another.
"""

import argparse
import asyncio

from pydantic import ValidationError

from order_agent.adapters.http.schemas import UserInvite
from order_agent.application import users
from order_agent.domain.errors import DomainError
from order_agent.domain.users import Role
from order_agent.logs import configure_logs, log_error
from order_agent.wiring import close_connections, get_identities, open_storage


async def main(email: str, name: str) -> None:
    try:
        # The same checks as an invitation sent from the site.
        data = UserInvite(email=email, name=name, role=Role.ADMIN)
        async with open_storage() as storage:
            user = await users.make_admin(
                storage, get_identities(), email=data.email, name=data.name
            )
    except (DomainError, ValidationError) as error:
        if isinstance(error, DomainError):
            log_error(error)
        raise SystemExit(str(error)) from error
    finally:
        await close_connections()
    print(
        f"{user.email} is an admin."
        if user.identity_id
        else f"{user.email} will be an admin when they accept the invitation."
    )


if __name__ == "__main__":
    configure_logs()
    parser = argparse.ArgumentParser(prog="python -m order_agent.make_admin")
    parser.add_argument("email")
    parser.add_argument("name", help="ignored if they already use the site")
    arguments = parser.parse_args()
    asyncio.run(main(arguments.email, arguments.name))
