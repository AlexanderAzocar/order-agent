from uuid import UUID

from fastapi import APIRouter, status

from order_agent.adapters.http.dependencies import (
    CurrentAdmin,
    IdentitiesDep,
    StorageDep,
)
from order_agent.adapters.http.schemas import UserInvite, UserOut, UserUpdate
from order_agent.application import users
from order_agent.domain.users import User

router = APIRouter(prefix="/users", tags=["users"])

# `response_model` picks what leaves the API: only the fields of `UserOut`.


@router.get("", response_model=list[UserOut])
async def list_users(_: CurrentAdmin, storage: StorageDep) -> list[User]:
    return await users.list_users(storage)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def invite_user(
    data: UserInvite, _: CurrentAdmin, storage: StorageDep, identities: IdentitiesDep
) -> User:
    return await users.invite_user(
        storage, identities, email=data.email, name=data.name, role=data.role
    )


@router.patch("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: UUID, data: UserUpdate, admin: CurrentAdmin, storage: StorageDep
) -> User:
    return await users.update_user(
        storage,
        user_id,
        changed_by=admin,
        role=data.role,
        is_active=data.is_active,
    )
