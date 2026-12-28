from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid7

from order_agent.domain.errors import ConflictError


class Role(StrEnum):
    ADMIN = "admin"  # Everything a reviewer does, plus managing users.
    REVIEWER = "reviewer"


@dataclass(kw_only=True)
class User:
    email: str  # Always lowercase.
    name: str
    role: Role
    password_hash: str
    is_active: bool = True
    id: UUID = field(default_factory=uuid7)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def change_access(
        self, *, changed_by: User, role: Role | None, is_active: bool | None
    ) -> None:
        """`None` leaves that part as it is."""
        # Nobody edits their own access, so there is always an admin left.
        if self.id == changed_by.id:
            raise ConflictError("You cannot change your own access")
        if role is not None:
            self.role = role
        if is_active is not None:
            self.is_active = is_active
