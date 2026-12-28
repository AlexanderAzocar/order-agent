from uuid import UUID

from order_agent.application.ports import Storage
from order_agent.application.security import hash_password
from order_agent.domain.errors import NotFoundError
from order_agent.domain.users import Role, User


async def list_users(storage: Storage) -> list[User]:
    return await storage.users.list_all()


async def create_user(
    storage: Storage, *, email: str, name: str, password: str, role: Role
) -> User:
    user = User(
        email=email.lower(),
        name=name,
        role=role,
        password_hash=await hash_password(password),
    )
    await storage.users.add(user)
    await storage.commit()
    return user


async def update_user(
    storage: Storage,
    user_id: UUID,
    *,
    changed_by: User,
    role: Role | None = None,
    is_active: bool | None = None,
) -> User:
    user = await storage.users.get_for_update(user_id)
    if user is None:
        raise NotFoundError("User not found")

    user.change_access(changed_by=changed_by, role=role, is_active=is_active)
    await storage.users.update(user)
    if not user.is_active:
        await storage.sessions.delete_all(user.id)
    await storage.commit()
    return user
