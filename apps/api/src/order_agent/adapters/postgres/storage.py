"""The `Storage` port, kept in Postgres."""

from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

import psycopg
from sqlalchemy import select, text, update
from sqlalchemy.exc import (
    DBAPIError,
    IntegrityError,
    InterfaceError,
    OperationalError,
)
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from sqlalchemy.ext.asyncio import AsyncSession

from order_agent.adapters.postgres.tables import UserRow
from order_agent.application.ports import UserRepository
from order_agent.domain.errors import ConflictError, UnavailableError
from order_agent.domain.users import User

EMAIL_TAKEN = "Someone already uses this email"


@contextmanager
def postgres_failures() -> Iterator[None]:
    """Turn a database that does not answer into our error. Any other is a bug."""
    try:
        yield
    except (OperationalError, InterfaceError, PoolTimeoutError) as error:
        raise UnavailableError("Database unavailable") from error
    except DBAPIError as error:
        _hide_values(error)
        raise


def _hide_values(error: DBAPIError) -> None:
    """The error ends in the log, and Postgres repeats the row in its detail.

    `hide_parameters` only covers what SQLAlchemy writes.
    """
    cause = error.orig
    if isinstance(cause, psycopg.Error) and (detail := cause.diag.message_detail):
        for one in (error, cause):
            one.args = (str(one.args[0]).replace(detail, "[hidden]"), *one.args[1:])


@contextmanager
def _taken(constraint: str, message: str) -> Iterator[None]:
    """Say so when that value is taken. Any other broken constraint is a bug."""
    try:
        yield
    except IntegrityError as error:
        cause = error.orig
        if (
            isinstance(cause, psycopg.Error)
            and cause.diag.constraint_name == constraint
        ):
            raise ConflictError(message) from error
        raise


def _to_user(row: UserRow) -> User:
    return User(
        id=row.id,
        email=row.email,
        name=row.name,
        role=row.role,
        is_active=row.is_active,
        identity_id=row.identity_id,
        created_at=row.created_at,
    )


class PostgresUsers:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[User]:
        rows = await self._session.scalars(
            select(UserRow).order_by(UserRow.name, UserRow.id)
        )
        return [_to_user(row) for row in rows]

    async def find_by_email(self, email: str) -> User | None:
        row = await self._session.scalar(select(UserRow).where(UserRow.email == email))
        return _to_user(row) if row else None

    async def find_by_identity(self, identity_id: str) -> User | None:
        row = await self._session.scalar(
            select(UserRow).where(UserRow.identity_id == identity_id)
        )
        return _to_user(row) if row else None

    async def get_for_update(self, user_id: UUID) -> User | None:
        row = await self._session.get(UserRow, user_id, with_for_update=True)
        return _to_user(row) if row else None

    async def add(self, user: User) -> None:
        self._session.add(
            UserRow(
                id=user.id,
                email=user.email,
                name=user.name,
                role=user.role,
                is_active=user.is_active,
                identity_id=user.identity_id,
                created_at=user.created_at,
            )
        )
        with _taken("uq_users_email", EMAIL_TAKEN):
            await self._session.flush()

    async def update(self, user: User) -> None:
        with _taken("uq_users_email", EMAIL_TAKEN):
            await self._session.execute(
                update(UserRow)
                .where(UserRow.id == user.id)
                .values(
                    email=user.email,
                    name=user.name,
                    role=user.role,
                    is_active=user.is_active,
                    identity_id=user.identity_id,
                )
            )


class PostgresStorage:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self.users: UserRepository = PostgresUsers(session)

    async def commit(self) -> None:
        await self._session.commit()

    async def ping(self) -> None:
        await self._session.execute(text("SELECT 1"))
