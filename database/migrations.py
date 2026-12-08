from __future__ import annotations

import logging
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, inspect
from sqlalchemy.ext.asyncio import AsyncEngine

log = logging.getLogger(__name__)

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"


def _upgrade(connection: Connection) -> None:
    cfg = Config()
    cfg.set_main_option("script_location", str(MIGRATIONS_DIR))
    cfg.attributes["connection"] = connection
    tables = set(inspect(connection).get_table_names())
    if "guild_settings" in tables and "alembic_version" not in tables:
        log.info("Existing pre-Alembic database detected, stamping baseline revision")
        command.stamp(cfg, "head")
    else:
        command.upgrade(cfg, "head")


async def run_migrations(engine: AsyncEngine) -> None:
    """Apply Alembic migrations; databases created before Alembic are stamped at the baseline."""
    async with engine.begin() as conn:
        await conn.run_sync(_upgrade)
    log.info("Database schema is up to date")
