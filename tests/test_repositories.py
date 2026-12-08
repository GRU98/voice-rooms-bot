from __future__ import annotations

import pytest

from database.engine import Database
from database.migrations import run_migrations
from database.repositories import BlockedUserRepository, GuildSettingsRepository, TemporaryChannelRepository


@pytest.fixture
async def db():
    database = Database("sqlite+aiosqlite:///:memory:")
    await run_migrations(database.engine)
    yield database
    await database.dispose()


async def test_settings_cache_is_write_through(db):
    repo = GuildSettingsRepository(db.session_factory)
    assert await repo.get(1) is None
    await repo.update(1, delete_delay=9)
    assert (await repo.get(1)).delete_delay == 9
    await repo.update(1, delete_delay=3)
    assert (await repo.get(1)).delete_delay == 3


async def test_room_lookup_tracks_add_and_delete(db):
    repo = TemporaryChannelRepository(db.session_factory)
    assert await repo.get_by_voice(10) is None
    await repo.add(guild_id=1, voice_channel_id=10, text_channel_id=None, owner_id=5, category_id=None)
    assert (await repo.get_by_voice(10)).owner_id == 5
    assert await repo.get_by_channel(10) is not None
    await repo.set_text_channel(10, 11)
    assert (await repo.get_by_channel(11)).voice_channel_id == 10
    await repo.delete(10)
    assert await repo.get_by_voice(10) is None
    assert await repo.get_by_channel(11) is None


async def test_blocked_users_removed_with_room(db):
    rooms = TemporaryChannelRepository(db.session_factory)
    blocked = BlockedUserRepository(db.session_factory)
    room = await rooms.add(guild_id=1, voice_channel_id=10, text_channel_id=None, owner_id=5, category_id=None)
    await blocked.add(room.id, 1, 99)
    await blocked.add(room.id, 1, 99)
    assert await blocked.list_user_ids(room.id) == [99]
    await rooms.delete(10)
    assert await blocked.list_user_ids(room.id) == []
