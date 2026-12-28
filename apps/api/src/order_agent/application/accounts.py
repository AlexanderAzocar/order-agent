"""Keep our users in step with the accounts they sign in with."""

from order_agent.application.ports import AccountNotice, Identities, Storage


async def account_changed(
    storage: Storage, identities: Identities, notice: AccountNotice
) -> None:
    """Notices may come late, twice or in the wrong order, and it ends the same."""
    found = await storage.users.find_by_identity(notice.identity_id)
    user = await storage.users.get_for_update(found.id) if found else None
    if user is None or user.identity_id != notice.identity_id:
        return

    if notice.is_deleted:
        user.unlink()
    else:
        # Asked now, because the notice may be older than the last change.
        email = await identities.find_email(notice.identity_id)
        if email is None or await storage.users.find_by_email(email):
            return  # Nothing new, or it belongs to another user.
        user.email = email
    await storage.users.update(user)
    await storage.commit()
