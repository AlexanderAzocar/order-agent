"""The `Identities` port, kept in Clerk."""

import json
import logging
from collections.abc import Iterator, Mapping
from contextlib import contextmanager

import httpx
from clerk_backend_api import Clerk, models
from clerk_backend_api.security import (
    AuthenticateRequestOptions,
    TokenVerificationErrorReason,
    authenticate_request_async,
)
from svix.webhooks import Webhook, WebhookVerificationError

from order_agent.application.ports import AccountNotice
from order_agent.domain.errors import (
    ConflictError,
    UnauthorizedError,
    UnavailableError,
)

logger = logging.getLogger(__name__)

# The token may be fine: it is Clerk, or our key, that failed.
CANNOT_VERIFY = {
    TokenVerificationErrorReason.JWK_FAILED_TO_LOAD,
    TokenVerificationErrorReason.JWK_REMOTE_INVALID,
    TokenVerificationErrorReason.SECRET_KEY_MISSING,
}


class ClerkIdentities:
    def __init__(
        self,
        *,
        secret_key: str,
        web_url: str,
        jwt_key: str | None = None,
        webhook_secret: str | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._http = httpx.AsyncClient(transport=transport, timeout=5)
        # Without `None` it retries for up to an hour while the person waits.
        self._clerk = Clerk(
            bearer_auth=secret_key, async_client=self._http, retry_config=None
        )
        self._options = AuthenticateRequestOptions(
            secret_key=secret_key,
            jwt_key=jwt_key,
            authorized_parties=[web_url],
            accepts_token=["session_token"],
        )
        self._join_url = f"{web_url}/join"
        self._webhook_secret = webhook_secret

    async def identify(self, token: str) -> str | None:
        request = httpx.Request(
            "GET", "/", headers={"Authorization": f"Bearer {token}"}
        )
        with _clerk_failures():
            state = await authenticate_request_async(request, self._options)
        if state.is_signed_in and state.payload:
            return str(state.payload["sub"])
        if state.reason in CANNOT_VERIFY:
            logger.error("Clerk could not verify a session: %s", state.message)
            raise UnavailableError("Sign-in is not available. Try again in a moment.")
        return None

    async def find_email(self, identity_id: str) -> str | None:
        with _clerk_failures():
            try:
                user = await self._clerk.users.get_async(user_id=identity_id)
            except models.ClerkErrors as error:
                if error.status_code == 404:  # Deleted while its token was still valid.
                    return None
                raise
        for address in user.email_addresses:
            if address.id == user.primary_email_address_id:
                verified = address.verification and address.verification.status
                return address.email_address.lower() if verified == "verified" else None
        return None

    async def invite(self, email: str) -> None:
        invitation = models.CreateInvitationRequestBody(
            email_address=email,
            redirect_url=self._join_url,
            # They may have an account already, or an invitation that was never used.
            ignore_existing=True,
        )
        with _clerk_failures():
            await self._clerk.invitations.create_async(request=invitation)

    def read_notice(
        self, headers: Mapping[str, str], body: bytes
    ) -> AccountNotice | None:
        if not self._webhook_secret:
            logger.error("A webhook arrived, and CLERK_WEBHOOK_SIGNING_SECRET is empty")
            raise UnavailableError("Webhooks are not configured")
        try:
            Webhook(self._webhook_secret).verify(body, dict(headers))
        except WebhookVerificationError as error:
            raise UnauthorizedError("The signature is not valid") from error

        event = json.loads(body)
        if event["type"] not in ("user.updated", "user.deleted"):
            return None
        return AccountNotice(
            identity_id=event["data"]["id"],
            is_deleted=event["type"] == "user.deleted",
        )

    async def create_account(self, email: str, password: str) -> str:
        """An account that can sign in at once. Only for the demo user."""
        with _clerk_failures():
            found = await self._clerk.users.list_async(
                request=models.GetUserListRequest(email_address=[email])
            )
            accounts = found if isinstance(found, list) else found.data
            if accounts:
                return accounts[0].id
            account = await self._clerk.users.create_async(
                email_address=[email],
                password=password,
                # It is a known password, on a test address, from any browser.
                skip_password_checks=True,
                skip_restriction_checks=True,
                bypass_client_trust=True,
            )
            return account.id

    async def close(self) -> None:
        await self._http.aclose()


@contextmanager
def _clerk_failures() -> Iterator[None]:
    """Turn Clerk's errors into ours."""
    try:
        yield
    except models.ClerkErrors as error:
        logger.warning("Clerk refused a request: %s", error)
        if error.status_code == 422:
            reason = error.data.errors[0].long_message
            raise ConflictError(reason) from error
        raise UnavailableError("Clerk refused the request") from error
    except (models.ClerkBaseError, models.NoResponseError, httpx.HTTPError) as error:
        logger.exception("Clerk does not answer")
        raise UnavailableError(
            "Sign-in is not available. Try again in a moment."
        ) from error
