"""Clerk without the network: real signed tokens, and an API that lives in memory."""

import base64
import json
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from svix.webhooks import Webhook

WEB_URL = "https://web.test"
SESSION_TOKEN = "cl_B7d4PD111AAA"  # How Clerk marks a session token.
WEBHOOK_SECRET = "whsec_" + base64.b64encode(b"invented-for-the-tests!!").decode()

_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PUBLIC_KEY = (
    _key.public_key()
    .public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    .decode()
)


def session_token(
    identity_id: str,
    *,
    site: str = WEB_URL,
    lasts: timedelta = timedelta(minutes=1),
    key: rsa.RSAPrivateKey = _key,
) -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {"sub": identity_id, "azp": site, "iat": now, "exp": now + lasts},
        key,
        algorithm="RS256",
        headers={"cat": SESSION_TOKEN, "kid": "ins_test"},
    )


def signed_notice(
    event: str, identity_id: str, *, secret: str = WEBHOOK_SECRET
) -> dict[str, Any]:
    """The body and headers of a webhook, as Clerk sends them."""
    body = json.dumps({"type": event, "data": {"id": identity_id}})
    now = datetime.now(UTC)
    return {
        "content": body,
        "headers": {
            "svix-id": "msg_1",
            "svix-timestamp": str(int(now.timestamp())),
            "svix-signature": Webhook(secret).sign("msg_1", now, body),
        },
    }


class FakeClerk:
    """What Clerk's API would answer. Set `is_down` to make every call fail."""

    def __init__(self) -> None:
        self.accounts: dict[str, dict[str, object]] = {}
        self.invitations: list[dict[str, object]] = []
        self.is_down = False
        self.refuses_invitations = False
        self.calls = 0

    def add_account(self, email: str, *, verified: bool = True) -> str:
        identity_id = f"user_{len(self.accounts)}"
        self.accounts[identity_id] = _account(identity_id, email, verified)
        return identity_id

    def change_email(self, identity_id: str, email: str) -> None:
        self.accounts[identity_id] = _account(identity_id, email, verified=True)

    def answer(self, request: httpx.Request) -> httpx.Response:
        self.calls += 1
        if self.is_down:
            raise httpx.ConnectError("Clerk is down", request=request)

        match request.method, request.url.path.removeprefix("/v1").split("/")[1:]:
            case "GET", ["users", identity_id] if identity_id in self.accounts:
                return httpx.Response(200, json=self.accounts[identity_id])
            case "POST", ["invitations"] if self.refuses_invitations:
                reason = "Email address must be a valid email address."
                error = {"code": "", "message": "is invalid", "long_message": reason}
                return httpx.Response(422, json={"errors": [error]})
            case "POST", ["invitations"]:
                invitation = json.loads(request.content)
                self.invitations.append(invitation)
                return httpx.Response(200, json=_invitation(invitation))
        return httpx.Response(404, json={"errors": []})


def _account(identity_id: str, email: str, verified: bool) -> dict[str, object]:
    empty = (
        "external_id primary_phone_number_id primary_web3_wallet_id username first_name"
        " last_name last_sign_in_at mfa_enabled_at mfa_disabled_at last_active_at"
        " legal_accepted_at lockout_expires_in_seconds verification_attempts_remaining"
    )
    off = (
        "has_image password_enabled two_factor_enabled totp_enabled backup_code_enabled"
        " banned locked delete_self_enabled create_organization_enabled"
    )
    lists = (
        "phone_numbers web3_wallets passkeys external_accounts saml_accounts"
        " enterprise_accounts"
    )
    return {
        "id": identity_id,
        "object": "user",
        "primary_email_address_id": "email_1",
        "email_addresses": [
            {
                "id": "email_1",
                "object": "email_address",
                "email_address": email,
                "reserved": False,
                "verification": {
                    "object": "verification_otp",
                    "status": "verified" if verified else "unverified",
                    "strategy": "email_code",
                    "attempts": 1,
                    "expire_at": 0,
                },
                "linked_to": [],
                "created_at": 0,
                "updated_at": 0,
            }
        ],
        "public_metadata": {},
        "created_at": 0,
        "updated_at": 0,
        **dict.fromkeys(empty.split()),
        **dict.fromkeys(off.split(), False),
        **{name: [] for name in lists.split()},
    }


def _invitation(sent: dict[str, object]) -> dict[str, object]:
    return {
        "object": "invitation",
        "id": "inv_1",
        "email_address": sent["email_address"],
        "public_metadata": {},
        "status": "pending",
        "created_at": 0,
        "updated_at": 0,
    }
