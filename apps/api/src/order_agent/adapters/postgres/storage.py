"""The `Storage` port, kept in Postgres."""

import logging
from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, select, text, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from order_agent.adapters.postgres.tables import SessionRow, UserRow
from order_agent.application.ports import SessionRepository, UserRepository
from order_agent.domain.errors import ConflictError, UnavailableError
from order_agent.domain.users import User

logger = logging.getLogger(__name__)


def _to_user(row: UserRow) -> User:
    return User(
        id=row.id,
        email=row.email,
        name=row.name,
        role=row.role,
        password_hash=row.password_hash,
        is_active=row.is_active,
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
                password_hash=user.password_hash,
                is_active=user.is_active,
                created_at=user.created_at,
            )
        )
        try:
            await self._session.flush()
        except IntegrityError as error:
            raise ConflictError("Someone already uses this email") from error

    async def update(self, user: User) -> None:
        await self._session.execute(
            update(UserRow)
            .where(UserRow.id == user.id)
            .values(
                email=user.email,
                name=user.name,
                role=user.role,
                password_hash=user.password_hash,
                is_active=user.is_active,
            )
        )


class PostgresSessions:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_user(self, token_hash: str, now: datetime) -> User | None:
        row = await self._session.scalar(
            select(UserRow)
            .join(SessionRow, SessionRow.user_id == UserRow.id)
            .where(
                SessionRow.token_hash == token_hash,
                SessionRow.expires_at > now,
                UserRow.is_active,
            )
        )
        return _to_user(row) if row else None

    async def add(self, token_hash: str, user_id: UUID, expires_at: datetime) -> None:
        self._session.add(
            SessionRow(token_hash=token_hash, user_id=user_id, expires_at=expires_at)
        )

    async def delete(self, token_hash: str) -> None:
        await self._session.execute(
            delete(SessionRow).where(SessionRow.token_hash == token_hash)
        )

    async def delete_all(self, user_id: UUID) -> None:
        await self._session.execute(
            delete(SessionRow).where(SessionRow.user_id == user_id)
        )

    async def delete_expired(self, user_id: UUID, now: datetime) -> None:
        await self._session.execute(
            delete(SessionRow).where(
                SessionRow.user_id == user_id, SessionRow.expires_at <= now
            )
        )


class PostgresStorage:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self.users: UserRepository = PostgresUsers(session)
        self.sessions: SessionRepository = PostgresSessions(session)

    async def commit(self) -> None:
        await self._session.commit()

    async def ping(self) -> None:
        try:
            await self._session.execute(text("SELECT 1"))
        except SQLAlchemyError as error:
            logger.exception("The database does not answer")
            raise UnavailableError("Database unavailable") from error
