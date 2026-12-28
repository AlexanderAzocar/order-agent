from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid7

from order_agent.domain.errors import ConflictError, ForbiddenError


class Role(StrEnum):
    ADMIN = "admin"  # Everything a reviewer does, plus managing users.
    REVIEWER = "reviewer"


@dataclass(kw_only=True)
class User:
    email: str  # Always lowercase.
    name: str
    role: Role
    is_active: bool = True
    identity_id: str | None = None  # Empty until they sign in for the first time.
    id: UUID = field(default_factory=uuid7)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def link(self, identity_id: str) -> None:
        """Tie this user to the account they sign in with."""
        # Only once: whoever inherits an email does not inherit its access.
        if self.identity_id not in (None, identity_id):
            raise ForbiddenError("This email already belongs to another account")
        self.identity_id = identity_id

    def unlink(self) -> None:
        """Their account no longer exists. To come back they need an invitation."""
        self.identity_id = None
        # Or a new account with the same email would get in without asking anyone.
        self.is_active = False

    def invite_again(self, *, name: str, role: Role) -> None:
        if self.identity_id is not None:
            raise ConflictError("Someone already uses this email")
        self.name = name
        self.role = role
        self.is_active = True

    def change_access(
        self, *, changed_by: User, role: Role | None, is_active: bool | None
    ) -> None:
        """`None` leaves that part as it is."""
        # Nobody edits their own access, so there is always an admin left. Unless they
        # delete their account: `make_admin.py` is for that.
        if self.id == changed_by.id:
            raise ConflictError("You cannot change your own access")
        if role is not None:
            self.role = role
        if is_active is not None:
            self.is_active = is_active
