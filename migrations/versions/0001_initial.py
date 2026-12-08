"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-12-08
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "guild_settings",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("guild_id", sa.BigInteger(), nullable=False),
        sa.Column("trigger_channel_id", sa.BigInteger(), nullable=True),
        sa.Column("category_id", sa.BigInteger(), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("default_user_limit", sa.Integer(), nullable=False),
        sa.Column("default_channel_name", sa.String(100), nullable=False),
        sa.Column("delete_delay", sa.Integer(), nullable=False),
        sa.Column("auto_transfer_owner", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_guild_settings_guild_id", "guild_settings", ["guild_id"], unique=True)

    op.create_table(
        "temporary_channels",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("guild_id", sa.BigInteger(), nullable=False),
        sa.Column("voice_channel_id", sa.BigInteger(), nullable=False),
        sa.Column("text_channel_id", sa.BigInteger(), nullable=True),
        sa.Column("owner_id", sa.BigInteger(), nullable=False),
        sa.Column("category_id", sa.BigInteger(), nullable=True),
        sa.Column("panel_message_id", sa.BigInteger(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_temporary_channels_guild_id", "temporary_channels", ["guild_id"])
    op.create_index("ix_temporary_channels_voice_channel_id", "temporary_channels", ["voice_channel_id"], unique=True)
    op.create_index("ix_temporary_channels_text_channel_id", "temporary_channels", ["text_channel_id"])
    op.create_index("ix_temporary_channels_owner_id", "temporary_channels", ["owner_id"])
    op.create_index("ix_temporary_channels_guild_owner", "temporary_channels", ["guild_id", "owner_id"])

    op.create_table(
        "user_presets",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("guild_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("base_name", sa.String(100), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("guild_id", "user_id", name="uq_preset_guild_user"),
    )
    op.create_index("ix_user_presets_guild_id", "user_presets", ["guild_id"])
    op.create_index("ix_user_presets_user_id", "user_presets", ["user_id"])

    op.create_table(
        "blocked_users",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "temporary_channel_id",
            sa.Integer(),
            sa.ForeignKey("temporary_channels.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("guild_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("temporary_channel_id", "user_id", name="uq_blocked_room_user"),
    )
    op.create_index("ix_blocked_users_temporary_channel_id", "blocked_users", ["temporary_channel_id"])
    op.create_index("ix_blocked_users_guild_user", "blocked_users", ["guild_id", "user_id"])


def downgrade() -> None:
    op.drop_table("blocked_users")
    op.drop_table("user_presets")
    op.drop_table("temporary_channels")
    op.drop_table("guild_settings")
