from __future__ import annotations

from types import SimpleNamespace

from utils.helpers import MAX_BASE_NAME, VOICE_PREFIX, LockRegistry, clean_name, format_room_name, split_room_name


def test_clean_name_collapses_whitespace_and_truncates():
    assert clean_name("  a   b \n c ") == "a b c"
    assert len(clean_name("x" * 500)) == MAX_BASE_NAME


def test_split_room_name():
    assert split_room_name("🔊・Room") == "Room"
    assert split_room_name("Plain") == "Plain"


def test_format_room_name_substitutes_user_and_limits_length():
    member = SimpleNamespace(display_name="Ivan", name="ivan")
    assert format_room_name("🔊・{user}'s Room", member) == "🔊・Ivan's Room"
    assert len(format_room_name("{user}" * 100, member)) == 100
    assert format_room_name("   ", member) == f"{VOICE_PREFIX}ivan"


def test_lock_registry_reuses_and_discards():
    reg = LockRegistry()
    lock = reg.get(1)
    assert reg.get(1) is lock
    reg.discard(1)
    assert reg.get(1) is not lock
