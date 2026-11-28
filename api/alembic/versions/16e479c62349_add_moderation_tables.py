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
    create_moderation_report_table()


def downgrade() -> None:
    drop_moderation_report_table()


def create_moderation_report_table():
    op.create_table(
        "moderation_report",
        sa.Column("description", sa.String(), nullable=False),
        sa.Column(
            "report_type",
            sa.Enum("user", "item", "chat", name="moderation_report_type"),
            nullable=False,
        ),
        sa.Column("created_by", sa.Integer(), nullable=True),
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
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["user.id"],
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_moderation_report_id"),
        "moderation_report",
        ["id"],
        unique=False,
    )


def drop_moderation_report_table():
    op.drop_index(op.f("ix_moderation_report_id"), table_name="moderation_report")
    op.drop_table("moderation_report")

    op.execute(text("DROP TYPE moderation_report_type"))
