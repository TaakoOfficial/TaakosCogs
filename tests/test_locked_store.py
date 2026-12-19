"""Contract tests for shared/locked_store.py against a real Red Config (JSON driver)."""

from __future__ import annotations

import asyncio
import random
import uuid
import weakref
from typing import TYPE_CHECKING

import pytest
from redbot.core import Config, _drivers
from redbot.core import config as config_module

from shared.locked_store import LockedStore, MissingError

if TYPE_CHECKING:
    from pathlib import Path

GUILD = 111


@pytest.fixture
def config(tmp_path: Path):
    driver = _drivers.get_driver("PyTest", str(random.randint(1, 999999)), data_path_override=tmp_path / uuid.uuid4().hex)
    config_module._config_cache = weakref.WeakValueDictionary()
    conf = Config(cog_name="PyTest", unique_identifier=driver.unique_cog_identifier, driver=driver, force_registration=True)
    conf.register_guild(items={}, next_id=1)
    return conf


@pytest.fixture
def store(config) -> LockedStore:
    return LockedStore(config, "items", counter="next_id")


def run(coro):
    return asyncio.run(coro)


def test_edit_writes_only_when_changed(config, store) -> None:
    async def scenario() -> None:
        await store.add(GUILD, lambda i: {"id": i, "n": 0})
        before = await config.guild_from_id(GUILD).items()
        assert await store.edit(GUILD, lambda tx: "noop") == "noop"
        assert await config.guild_from_id(GUILD).items() == before
        await store.update(GUILD, 1, lambda record: record.update(n=5))
        assert (await config.guild_from_id(GUILD).items())["1"]["n"] == 5

    run(scenario())


def test_exception_inside_edit_writes_nothing(config, store) -> None:
    async def scenario() -> None:
        await store.add(GUILD, lambda i: {"id": i, "n": 0})

        def boom(tx) -> None:
            tx.items["1"]["n"] = 99
            tx.new_id()
            raise RuntimeError("abort")

        with pytest.raises(RuntimeError):
            await store.edit(GUILD, boom)
        assert (await config.guild_from_id(GUILD).items())["1"]["n"] == 0
        assert await config.guild_from_id(GUILD).next_id() == 2

    run(scenario())


def test_concurrent_updates_are_not_lost(config, store) -> None:
    async def scenario() -> None:
        await store.add(GUILD, lambda i: {"id": i, "count": 0})

        async def bump() -> None:
            await store.update(GUILD, 1, lambda record: record.__setitem__("count", record["count"] + 1))

        await asyncio.gather(*(bump() for _ in range(50)))
        assert (await config.guild_from_id(GUILD).items())["1"]["count"] == 50

    run(scenario())


def test_capacity_check_and_write_share_one_critical_section(store) -> None:
    async def scenario() -> None:
        await store.add(GUILD, lambda i: {"id": i, "capacity": 10, "going": []})

        def rsvp(user: int):
            def apply(record: dict) -> None:
                if len(record["going"]) < record["capacity"]:
                    record["going"].append(user)

            return apply

        await asyncio.gather(*(store.update(GUILD, 1, rsvp(user)) for user in range(40)))
        assert len((await store.read(GUILD))["1"]["going"]) == 10

    run(scenario())


def test_ids_are_unique_under_concurrency_and_continue_from_legacy_counter(config, store) -> None:
    async def scenario() -> None:
        await config.guild_from_id(GUILD).next_id.set(40)
        records = await asyncio.gather(*(store.add(GUILD, lambda i: {"id": i}) for _ in range(20)))
        ids = [record["id"] for record in records]
        assert sorted(ids) == list(range(40, 60))
        assert await config.guild_from_id(GUILD).next_id() == 60

    run(scenario())


def test_ids_skip_existing_keys_even_if_counter_is_stale(config, store) -> None:
    async def scenario() -> None:
        await config.guild_from_id(GUILD).items.set({"7": {"id": 7}})
        assert (await store.add(GUILD, lambda i: {"id": i}))["id"] == 8

    run(scenario())


def test_several_ids_in_one_edit_are_distinct(store) -> None:
    async def scenario() -> None:
        def make_three(tx) -> list[int]:
            ids = [tx.new_id() for _ in range(3)]
            for new_id in ids:
                tx.items[str(new_id)] = {"id": new_id}
            return ids

        assert await store.edit(GUILD, make_three) == [1, 2, 3]
        assert sorted(await store.read(GUILD)) == ["1", "2", "3"]

    run(scenario())


def test_update_raises_missing_for_unknown_key(store) -> None:
    async def scenario() -> None:
        with pytest.raises(MissingError):
            await store.update(GUILD, 404, lambda record: None)

    run(scenario())


def test_read_returns_a_copy(store) -> None:
    async def scenario() -> None:
        await store.add(GUILD, lambda i: {"id": i, "tags": []})
        snapshot = await store.read(GUILD)
        snapshot["1"]["tags"].append("x")
        assert (await store.read(GUILD))["1"]["tags"] == []

    run(scenario())


def test_async_functions_are_rejected_so_nothing_awaits_under_the_lock(store) -> None:
    async def scenario() -> None:
        async def bad(tx) -> None:
            return None

        with pytest.raises(TypeError):
            await store.edit(GUILD, bad)
        with pytest.raises(TypeError):
            await store.edit(GUILD, lambda tx: asyncio.sleep(0))
        # The lock was released: a normal edit still works.
        assert await store.edit(GUILD, lambda tx: "ok") == "ok"

    run(scenario())


def test_edit_all_guilds_runs_once_per_guild_with_data(config, store) -> None:
    async def scenario() -> None:
        await store.add(1, lambda i: {"id": i, "user": 5})
        await store.add(2, lambda i: {"id": i, "user": 6})

        def scrub(tx) -> int:
            removed = [key for key, record in tx.items.items() if record["user"] == 5]
            for key in removed:
                del tx.items[key]
            return len(removed)

        assert await store.edit(None, scrub) == {1: 1, 2: 0}
        assert await store.read(1) == {}
        assert list(await store.read(2)) == ["1"]

    run(scenario())
