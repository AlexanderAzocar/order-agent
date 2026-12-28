from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from order_agent.errors import ConflictError, NotFoundError
from order_agent.models import User, UserSession
from order_agent.schemas import UserCreate, UserUpdate
from order_agent.security import hash_password


async def list_users(session: AsyncSession) -> Sequence[User]:
    users = await session.scalars(select(User).order_by(User.name, User.id))
    return users.all()


async def create_user(session: AsyncSession, data: UserCreate) -> User:
    user = User(
        email=data.email.lower(),
        name=data.name,
        role=data.role,
        password_hash=await hash_password(data.password),
    )
    session.add(user)
    try:
        await session.commit()
    except IntegrityError as error:
        raise ConflictError("Someone already uses this email") from error
    return user


async def update_user(
    session: AsyncSession, user_id: UUID, data: UserUpdate, *, changed_by: User
) -> User:
    # Nobody edits their own access, so there is always an admin left.
    if user_id == changed_by.id:
        raise ConflictError("You cannot change your own access")

    user = await session.get(User, user_id)
    if user is None:
        raise NotFoundError("User not found")

    if data.role is not None:
        user.role = data.role
    if data.is_active is not None:
        user.is_active = data.is_active
        if not user.is_active:
            await session.execute(
                delete(UserSession).where(UserSession.user_id == user.id)
            )
    await session.commit()
    return user
