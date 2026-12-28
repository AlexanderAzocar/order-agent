from uuid import UUID

from order_agent.application.ports import Identities, Storage
from order_agent.domain.errors import NotFoundError
from order_agent.domain.users import Role, User


async def list_users(storage: Storage) -> list[User]:
    return await storage.users.list_all()


async def invite_user(
    storage: Storage, identities: Identities, *, email: str, name: str, role: Role
) -> User:
    """Also sends it again to someone who has no account yet, or no longer has one."""
    found = await storage.users.find_by_email(email.lower())
    user = await storage.users.get_for_update(found.id) if found else None
    if user is None:
        user = User(email=email.lower(), name=name, role=role)
        await storage.users.add(user)
    else:
        user.invite_again(name=name, role=role)
        await storage.users.update(user)
    # Before the commit: if the invitation fails, nothing is saved either.
    await identities.invite(user.email)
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
    await storage.commit()
    return user
