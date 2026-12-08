from __future__ import annotations

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import inspect, text

from database.engine import Database
from database.migrations import run_migrations
from database.models import Base

INSERT_SETTINGS = text(
    "INSERT INTO guild_settings (guild_id, enabled, default_user_limit, default_channel_name, "
    "delete_delay, auto_transfer_owner, created_at, updated_at) "
    "VALUES (1, 1, 0, 'x', 5, 1, '2026-01-01', '2026-01-01')"
)


def _diff(sync_conn):
    return compare_metadata(MigrationContext.configure(sync_conn), Base.metadata)


async def test_migrations_match_models(tmp_path):
    db = Database(f"sqlite+aiosqlite:///{tmp_path / 'm.db'}")
    await run_migrations(db.engine)
    async with db.engine.connect() as conn:
        assert await conn.run_sync(_diff) == []
    await db.dispose()


async def test_legacy_database_is_stamped_not_recreated(tmp_path):
    db = Database(f"sqlite+aiosqlite:///{tmp_path / 'legacy.db'}")
    async with db.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(INSERT_SETTINGS)
    await run_migrations(db.engine)
    await run_migrations(db.engine)
    async with db.engine.connect() as conn:
        tables = await conn.run_sync(lambda c: set(inspect(c).get_table_names()))
        count = (await conn.execute(text("SELECT count(*) FROM guild_settings"))).scalar()
    assert "alembic_version" in tables
    assert count == 1
    await db.dispose()
