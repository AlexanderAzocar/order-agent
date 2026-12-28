"""What a route can ask for: the storage and who is signed in."""

from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status

from order_agent.application import auth
from order_agent.application.ports import Storage
from order_agent.domain.users import Role, User
from order_agent.wiring import open_storage

COOKIE = "session"

SessionToken = Annotated[str | None, Cookie(alias=COOKIE)]


async def get_storage() -> AsyncIterator[Storage]:
    async with open_storage() as storage:
        yield storage


StorageDep = Annotated[Storage, Depends(get_storage)]


async def current_user(storage: StorageDep, token: SessionToken = None) -> User:
    user = await auth.find_user(storage, token) if token else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not signed in")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


async def require_admin(user: CurrentUser) -> User:
    if user.role is not Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only an admin can do this")
    return user


CurrentAdmin = Annotated[User, Depends(require_admin)]
