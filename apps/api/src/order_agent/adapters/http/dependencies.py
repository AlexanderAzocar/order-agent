"""What a route can ask for: the storage and who is signed in."""

from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from order_agent.application import auth
from order_agent.application.ports import Identities, Storage
from order_agent.domain.errors import ForbiddenError
from order_agent.domain.users import Role, User
from order_agent.wiring import get_identities, open_storage


async def get_storage() -> AsyncIterator[Storage]:
    async with open_storage() as storage:
        yield storage


StorageDep = Annotated[Storage, Depends(get_storage)]
IdentitiesDep = Annotated[Identities, Depends(get_identities)]

# Without `auto_error`, a missing token gives the same answer as an invalid one.
BearerToken = Annotated[
    HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))
]


async def current_user(
    storage: StorageDep, identities: IdentitiesDep, bearer: BearerToken
) -> User:
    token = bearer.credentials if bearer else None
    return await auth.authenticate(storage, identities, token)


CurrentUser = Annotated[User, Depends(current_user)]


async def require_admin(user: CurrentUser) -> User:
    if user.role is not Role.ADMIN:
        raise ForbiddenError("Only an admin can do this")
    return user


CurrentAdmin = Annotated[User, Depends(require_admin)]
