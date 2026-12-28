"""sign in with clerk

Revision ID: 0003
Revises: 0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_index(op.f("ix_sessions_user_id"), table_name="sessions")
    op.drop_table("sessions")
    op.add_column("users", sa.Column("identity_id", sa.String(), nullable=True))
    op.create_unique_constraint(op.f("uq_users_identity_id"), "users", ["identity_id"])
    op.drop_column("users", "password_hash")


def downgrade() -> None:
    # The passwords are gone. An empty hash matches none, so nobody can sign in with it.
    op.add_column(
        "users",
        sa.Column("password_hash", sa.String(), server_default="", nullable=False),
    )
    op.alter_column("users", "password_hash", server_default=None)
    op.drop_constraint(op.f("uq_users_identity_id"), "users", type_="unique")
    op.drop_column("users", "identity_id")
    op.create_table(
        "sessions",
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_sessions_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("token_hash", name=op.f("pk_sessions")),
    )
    op.create_index(op.f("ix_sessions_user_id"), "sessions", ["user_id"], unique=False)
