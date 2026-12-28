import asyncio
import hashlib
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_hasher = PasswordHasher()

# Checked when the email does not exist, so both failures take the same time and
# the response does not reveal who has an account.
_UNKNOWN_USER_HASH = _hasher.hash(secrets.token_urlsafe())


async def hash_password(password: str) -> str:
    # Hashing is slow on purpose; a thread keeps the server answering meanwhile.
    return await asyncio.to_thread(_hasher.hash, password)


async def verify_password(password: str, password_hash: str | None) -> bool:
    try:
        await asyncio.to_thread(
            _hasher.verify, password_hash or _UNKNOWN_USER_HASH, password
        )
    except VerifyMismatchError:
        return False
    return password_hash is not None


def new_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    # The token is already random, so a fast hash is enough.
    return hashlib.sha256(token.encode()).hexdigest()
