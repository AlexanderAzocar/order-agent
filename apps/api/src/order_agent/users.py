from collections.abc import Sequence
from uuid import UUID

from fastapi import APIRouter, status

from order_agent import user_service
from order_agent.auth import CurrentAdmin
from order_agent.db import SessionDep
from order_agent.models import User
from order_agent.schemas import UserCreate, UserOut, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])

# `response_model` picks what leaves the API: only the fields of `UserOut`.


@router.get("", response_model=list[UserOut])
async def list_users(_: CurrentAdmin, session: SessionDep) -> Sequence[User]:
    return await user_service.list_users(session)


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(data: UserCreate, _: CurrentAdmin, session: SessionDep) -> User:
    return await user_service.create_user(session, data)


@router.patch("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: UUID, data: UserUpdate, admin: CurrentAdmin, session: SessionDep
) -> User:
    return await user_service.update_user(session, user_id, data, changed_by=admin)
