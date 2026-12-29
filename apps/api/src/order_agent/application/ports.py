"""What the application needs from outside, in our own words.

An adapter implements each port, and `wiring.py` picks which one is plugged in.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from order_agent.domain.users import User


@dataclass(frozen=True)
class AccountNotice:
    """Someone changed or deleted the account they sign in with."""

    identity_id: str
    is_deleted: bool


class Identities(Protocol):
    """Who people are. What they may do is ours, and lives in `User`.

    Every method raises `UnavailableError` if the service does not answer.
    """

    async def identify(self, token: str) -> str | None:
        """The account behind a session token, or `None` if the token is not valid."""
        ...

    async def find_email(self, identity_id: str) -> str | None:
        """The email they proved to own, in lowercase."""
        ...

    async def invite(self, email: str) -> None:
        """Send a link to create an account."""
        ...

    def read_notice(
        self, headers: Mapping[str, str], body: bytes
    ) -> AccountNotice | None:
        """What the service tells us, or `None` if it is not about a change we follow.

        Raises `UnauthorizedError` if the service did not sign it.
        """
        ...


class UserRepository(Protocol):
    async def list_all(self) -> list[User]:
        """Ordered by name."""
        ...

    async def find_by_email(self, email: str) -> User | None: ...

    async def find_by_identity(self, identity_id: str) -> User | None: ...

    async def get_for_update(self, user_id: UUID) -> User | None:
        """Two changes to the same user wait for each other until `commit`."""
        ...

    async def add(self, user: User) -> None:
        """Raises `ConflictError` if someone already uses the email."""
        ...

    async def update(self, user: User) -> None:
        """Raises `ConflictError` if someone already uses the email."""
        ...


class Storage(Protocol):
    """Where the data lives. Nothing is saved until `commit`.

    Every method raises `UnavailableError` if it does not answer.
    """

    users: UserRepository

    async def commit(self) -> None: ...

    async def ping(self) -> None: ...
