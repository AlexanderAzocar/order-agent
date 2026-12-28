from order_agent.application.ports import Identities, Storage
from order_agent.domain.errors import ForbiddenError, UnauthorizedError
from order_agent.domain.users import User


async def authenticate(
    storage: Storage, identities: Identities, token: str | None
) -> User:
    """The user behind a session token, read again on every request.

    The token outlives a change of access by up to a minute; our own record does not.
    """
    identity_id = await identities.identify(token) if token else None
    if identity_id is None:
        raise UnauthorizedError("Not signed in")

    user = await storage.users.find_by_identity(identity_id)
    if user is None:
        user = await _first_sign_in(storage, identities, identity_id)
    if user is None or not user.is_active:
        raise ForbiddenError("You do not have access. Ask an admin to invite you.")
    return user


async def _first_sign_in(
    storage: Storage, identities: Identities, identity_id: str
) -> User | None:
    """Find the invited user by email, and remember their account from now on."""
    email = await identities.find_email(identity_id)
    invited = await storage.users.find_by_email(email) if email else None
    user = await storage.users.get_for_update(invited.id) if invited else None
    # Without access they are not linked, so an admin can still invite them again.
    if user is None or not user.is_active:
        return None

    user.link(identity_id)
    await storage.users.update(user)
    await storage.commit()
    return user
