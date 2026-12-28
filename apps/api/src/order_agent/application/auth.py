from datetime import UTC, datetime, timedelta

from order_agent.application.ports import Storage
from order_agent.application.security import hash_token, new_token, verify_password
from order_agent.domain.errors import UnauthorizedError
from order_agent.domain.users import User

SESSION_LIFETIME = timedelta(days=7)


async def login(storage: Storage, email: str, password: str) -> tuple[User, str]:
    """Open a session. Returns its owner and the token that proves it."""
    user = await storage.users.find_by_email(email.lower())
    password_matches = await verify_password(
        password, user.password_hash if user else None
    )
    if user is None or not password_matches or not user.is_active:
        raise UnauthorizedError("Wrong email or password")

    now = datetime.now(UTC)
    token = new_token()
    await storage.sessions.delete_expired(user.id, now)
    await storage.sessions.add(hash_token(token), user.id, now + SESSION_LIFETIME)
    await storage.commit()
    return user, token


async def logout(storage: Storage, token: str) -> None:
    await storage.sessions.delete(hash_token(token))
    await storage.commit()


async def find_user(storage: Storage, token: str) -> User | None:
    """The active user behind a token, or `None` if it expired or never existed."""
    return await storage.sessions.find_user(hash_token(token), datetime.now(UTC))
