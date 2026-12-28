from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from order_agent.errors import UnauthorizedError
from order_agent.models import User, UserSession
from order_agent.security import hash_token, new_token, verify_password

SESSION_LIFETIME = timedelta(days=7)


async def login(session: AsyncSession, email: str, password: str) -> tuple[User, str]:
    """Open a session. Returns its owner and the token that proves it."""
    user = await session.scalar(select(User).where(User.email == email.lower()))
    password_matches = await verify_password(
        password, user.password_hash if user else None
    )
    if user is None or not password_matches or not user.is_active:
        raise UnauthorizedError("Wrong email or password")

    now = datetime.now(UTC)
    token = new_token()
    await session.execute(
        delete(UserSession).where(
            UserSession.user_id == user.id, UserSession.expires_at <= now
        )
    )
    session.add(
        UserSession(
            token_hash=hash_token(token),
            user_id=user.id,
            expires_at=now + SESSION_LIFETIME,
        )
    )
    await session.commit()
    return user, token


async def logout(session: AsyncSession, token: str) -> None:
    await session.execute(
        delete(UserSession).where(UserSession.token_hash == hash_token(token))
    )
    await session.commit()


async def find_user(session: AsyncSession, token: str) -> User | None:
    """The active user behind a token, or `None` if it expired or never existed."""
    return await session.scalar(
        select(User)
        .join(UserSession, UserSession.user_id == User.id)
        .where(
            UserSession.token_hash == hash_token(token),
            UserSession.expires_at > datetime.now(UTC),
            User.is_active,
        )
    )
