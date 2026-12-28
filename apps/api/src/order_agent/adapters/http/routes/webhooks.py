from fastapi import APIRouter, Request, status

from order_agent.adapters.http.dependencies import IdentitiesDep, StorageDep
from order_agent.application import accounts

# Outside the docs and the generated types: only the identity service calls it.
router = APIRouter(prefix="/webhooks", include_in_schema=False)


@router.post("/accounts", status_code=status.HTTP_204_NO_CONTENT)
async def account_changed(
    request: Request, storage: StorageDep, identities: IdentitiesDep
) -> None:
    """Open to the internet: the signature of the notice is what protects it."""
    # The signature covers the exact bytes, so the body is not parsed here.
    notice = identities.read_notice(request.headers, await request.body())
    if notice:
        await accounts.account_changed(storage, identities, notice)
