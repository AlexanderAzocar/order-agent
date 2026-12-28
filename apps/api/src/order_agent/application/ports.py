"""What the application needs from outside, in our own words.

An adapter implements each port, and `wiring.py` picks which one is plugged in.
"""

from datetime import datetime
from typing import Protocol
from uuid import UUID

from order_agent.domain.users import User


class UserRepository(Protocol):
    async def list_all(self) -> list[User]:
        """Ordered by name."""
        ...

    async def find_by_email(self, email: str) -> User | None: ...

    async def get_for_update(self, user_id: UUID) -> User | None:
        """Two changes to the same user wait for each other until `commit`."""
        ...

    async def add(self, user: User) -> None:
        """Raises `ConflictError` if someone already uses the email."""
        ...

    async def update(self, user: User) -> None: ...


class SessionRepository(Protocol):
    """Who is signed in. It only knows the hash of each token."""

    async def find_user(self, token_hash: str, now: datetime) -> User | None:
        """The active user behind a session that has not expired."""
        ...

    async def add(
        self, token_hash: str, user_id: UUID, expires_at: datetime
    ) -> None: ...

    async def delete(self, token_hash: str) -> None: ...

    async def delete_all(self, user_id: UUID) -> None: ...

    async def delete_expired(self, user_id: UUID, now: datetime) -> None: ...


class Storage(Protocol):
    """Where the data lives. Nothing is saved until `commit`."""

    users: UserRepository
    sessions: SessionRepository

    async def commit(self) -> None: ...

    async def ping(self) -> None:
        """Raises `UnavailableError` if it does not answer."""
        ...
