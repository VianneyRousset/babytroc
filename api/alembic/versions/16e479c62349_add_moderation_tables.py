"""add moderation tables

Revision ID: 16e479c62349
Revises: 49ba9ac4237e
Create Date: 2025-04-21 15:23:58.025539
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "16e479c62349"
down_revision: str | None = "49ba9ac4237e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    create_moderation_reporting_table()


def downgrade() -> None:
    drop_moderation_reporting_table()


def create_moderation_reporting_table():
    op.create_table(
        "moderation_reporting",
        sa.Column("description", sa.String(), nullable=False),
        sa.Column(
            "type",
            sa.Enum("user", "item", "chat", name="moderation_reporting_type"),
            nullable=False,
        ),
        sa.Column("reporter_id", sa.Integer(), nullable=True),
        sa.Column(
            "creation_date",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "saved_info",
            JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "context",
            JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(always=True),
            autoincrement=True,
            nullable=False,
        ),
        sa.Column(
            "treated",
            sa.Boolean(),
            server_default="false",
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["reporter_id"],
            ["user.id"],
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_moderation_reporting_id"),
        "moderation_reporting",
        ["id"],
        unique=False,
    )


def drop_moderation_reporting_table():
    op.drop_index(op.f("ix_moderation_reporting_id"), table_name="moderation_reporting")
    op.drop_table("moderation_reporting")

    op.execute(text("DROP TYPE moderation_reporting_type"))
