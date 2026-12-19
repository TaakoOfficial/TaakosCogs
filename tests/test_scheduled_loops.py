"""Scheduled-loop robustness: isolation per guild, commit-after-send, no stale write-back."""

from __future__ import annotations

import asyncio
import logging
import random
import uuid
import weakref
from types import SimpleNamespace
from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest
from discord.ext import tasks
from redbot.core import Config, _drivers
from redbot.core import config as config_module

from rolemanager.rolemanager import RoleManager
from rpcalander.rpcalander import RPCalander
from shared.guild_pass import each_guild, restart_later

if TYPE_CHECKING:
    from pathlib import Path

LOG = logging.getLogger("test")


def make_config(tmp_path: Path, **defaults) -> Config:
    driver = _drivers.get_driver("PyTest", str(random.randint(1, 999999)), data_path_override=tmp_path / uuid.uuid4().hex)
    config_module._config_cache = weakref.WeakValueDictionary()
    config = Config(cog_name="PyTest", unique_identifier=driver.unique_cog_identifier, driver=driver, force_registration=True)
    config.register_guild(**defaults)
    return config


def test_each_guild_isolates_failures(caplog) -> None:
    seen: list[int] = []

    async def fn(guild) -> None:
        if guild.id == 2:
            raise KeyError("bad data")
        seen.append(guild.id)

    guilds = [SimpleNamespace(id=1), SimpleNamespace(id=2), SimpleNamespace(id=3)]
    failures = asyncio.run(each_guild(guilds, fn, log=LOG, what="test pass"))
    assert (failures, seen) == (1, [1, 3])
    assert "failed for 2" in caplog.text


def test_each_guild_does_not_swallow_cancellation() -> None:
    async def fn(_guild) -> None:
        raise asyncio.CancelledError

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(each_guild([SimpleNamespace(id=1)], fn, log=LOG, what="x"))


def test_restart_later_revives_a_dead_loop() -> None:
    starts: list[int] = []

    async def scenario() -> None:
        @tasks.loop(seconds=3600)
        async def loop() -> None:
            starts.append(1)

        loop.start()
        await asyncio.sleep(0.05)
        loop.cancel()
        await asyncio.sleep(0.05)
        assert not loop.is_running()
        restart_later(loop, LOG, delay=0.05)
        await asyncio.sleep(0.3)
        assert loop.is_running()
        loop.cancel()

    asyncio.run(scenario())
    assert len(starts) == 2


def test_rpcalander_failed_send_does_not_consume_the_day(tmp_path) -> None:
    config = make_config(tmp_path, channel_id=5, current_date="01-01-2026", time_zone="UTC", last_posted=None)
    cog = object.__new__(RPCalander)
    cog._config = config
    channel = MagicMock()
    channel.send = AsyncMock(side_effect=discord.HTTPException(MagicMock(status=500), "boom"))
    cog.bot = SimpleNamespace(get_channel=lambda _id: channel, get_guild=lambda _id: None)

    async def scenario() -> tuple[str, str | None]:
        settings = await config.guild_from_id(1).all()
        with pytest.raises(discord.HTTPException):
            await cog._post_guild_update(1, settings)
        after_failure = await config.guild_from_id(1).all()
        channel.send = AsyncMock()
        await cog._post_guild_update(1, after_failure)
        after_success = await config.guild_from_id(1).all()
        return after_failure["current_date"], after_success["current_date"], after_success["last_posted"]

    unchanged, advanced, last_posted = asyncio.run(scenario())
    assert unchanged == "01-01-2026"
    assert advanced == "01-02-2026"
    assert last_posted


def test_temp_sweeper_keeps_roles_granted_during_the_sweep(tmp_path) -> None:
    config = make_config(tmp_path, temporary_roles=[])
    cog = object.__new__(RoleManager)
    cog.config = config
    expired = {"member_id": 10, "role_id": 20, "expires_at": 100, "granted_by": 1}
    granted_meanwhile = {"member_id": 11, "role_id": 21, "expires_at": 10**12, "granted_by": 1}

    async def expire(_guild, item, _now) -> bool:
        # An admin grants another temporary role while this one is being removed.
        async with config.guild_from_id(1).temporary_roles() as current:
            current.append(granted_meanwhile)
        return item is expired

    cog._expire_temporary_role = expire
    cog.bot = SimpleNamespace(get_guild=lambda _id: SimpleNamespace(id=1))

    async def scenario():
        await config.guild_from_id(1).temporary_roles.set([expired])
        await cog._sweep_guild(1, [expired], 500)
        return await config.guild_from_id(1).temporary_roles()

    assert asyncio.run(scenario()) == [granted_meanwhile]


# --- operationscenter retry queue and giveaway announcements ------------------------------------


def _ops_cog(tmp_path: Path, handler):
    from operationscenter.operationscenter import OperationsCenter

    config = make_config(tmp_path, retry_queue=[], next_retry_id=1)
    cog = object.__new__(OperationsCenter)
    cog.config = config
    cog._locks = {}
    target = SimpleNamespace(retry_integration_event=handler)
    cog.bot = SimpleNamespace(get_cog=lambda _name: target)
    cog._now = lambda: 1_000
    return cog, config


def _queued(retry_id: int = 1) -> dict:
    return {
        "retry_id": retry_id,
        "target_cog": "Partner",
        "event": "e",
        "payload": {},
        "attempts": 0,
        "next_attempt_at": 0,
        "last_error": "",
        "created_at": 0,
    }


def test_retry_item_stays_queued_while_its_handler_runs(tmp_path) -> None:
    seen_during: list[list[dict]] = []
    holder: dict = {}

    async def handler(_guild, _event, _payload) -> None:
        seen_during.append(await holder["config"].guild_from_id(1).retry_queue())

    cog, config = _ops_cog(tmp_path, handler)
    holder["config"] = config

    async def scenario():
        await config.guild_from_id(1).retry_queue.set([_queued()])
        counts = await cog._process_retries(SimpleNamespace(id=1))
        return counts, await config.guild_from_id(1).retry_queue()

    counts, after = asyncio.run(scenario())
    assert counts == (1, 0)
    assert after == []
    # A crash at this point would have kept the item: it was still queued, leased, during the call.
    assert [item["retry_id"] for item in seen_during[0]] == [1]
    assert seen_during[0][0]["in_flight_until"] > 1_000


def test_failed_retry_is_rescheduled_and_leased_item_is_skipped(tmp_path) -> None:
    async def handler(_guild, _event, _payload) -> None:
        raise RuntimeError("partner down")

    cog, config = _ops_cog(tmp_path, handler)

    async def scenario():
        leased = {**_queued(2), "in_flight_until": 5_000}
        await config.guild_from_id(1).retry_queue.set([_queued(1), leased])
        counts = await cog._process_retries(SimpleNamespace(id=1))
        return counts, await config.guild_from_id(1).retry_queue()

    counts, queue = asyncio.run(scenario())
    assert counts == (0, 1)  # the leased item belongs to another pass
    by_id = {item["retry_id"]: item for item in queue}
    assert by_id[1]["attempts"] == 1
    assert by_id[1]["next_attempt_at"] > 1_000
    assert "in_flight_until" not in by_id[1]
    assert by_id[2]["in_flight_until"] == 5_000


def test_giveaway_announcement_failure_is_retried_not_lost(tmp_path) -> None:
    from giveaway.giveaway import Giveaway

    config = make_config(tmp_path, giveaways={})
    cog = object.__new__(Giveaway)
    cog.config = config
    cog._giveaway_locks = {}
    channel = MagicMock(spec=discord.TextChannel)
    channel.send = AsyncMock(side_effect=discord.HTTPException(MagicMock(status=500), "boom"))
    guild = SimpleNamespace(id=1, get_channel=lambda _id: channel)
    record = {"status": "ended", "announced": False, "ended_at": 1_000, "channel_id": 9, "prize": "Cake", "winner_ids": [7]}

    async def scenario():
        await config.guild_from_id(1).giveaways.set({"55": record})
        await cog._retry_announcements(guild, {"55": record}, 1_100)
        first = (await config.guild_from_id(1).giveaways())["55"]["announced"]
        channel.send = AsyncMock()
        await cog._retry_announcements(guild, {"55": record}, 1_200)
        second = (await config.guild_from_id(1).giveaways())["55"]["announced"]
        await cog._retry_announcements(guild, {"55": record}, 1_300)  # already announced: no resend
        return first, second, channel.send.await_count

    first, second, sends = asyncio.run(scenario())
    assert (first, second, sends) == (False, True, 1)


def test_giveaway_announcement_is_abandoned_after_an_hour(tmp_path) -> None:
    from giveaway.giveaway import Giveaway

    config = make_config(tmp_path, giveaways={})
    cog = object.__new__(Giveaway)
    cog.config = config
    cog._giveaway_locks = {}
    channel = MagicMock(spec=discord.TextChannel)
    channel.send = AsyncMock()
    guild = SimpleNamespace(id=1, get_channel=lambda _id: channel)
    record = {"status": "ended", "announced": False, "ended_at": 0, "channel_id": 9, "prize": "Cake", "winner_ids": []}

    async def scenario():
        await config.guild_from_id(1).giveaways.set({"55": record})
        await cog._retry_announcements(guild, {"55": record}, 4_000)
        return (await config.guild_from_id(1).giveaways())["55"]["announced"]

    assert asyncio.run(scenario()) is True
    channel.send.assert_not_awaited()


# --- randomweather daily post and communitypulse erasure ------------------------------------------


def test_daily_post_catches_a_late_tick_exactly_once() -> None:
    from datetime import datetime

    import pytz

    from randomweather.time_utils import daily_post_due

    tz = pytz.timezone("UTC")
    at = lambda hour, minute: datetime(2026, 5, 4, hour, minute, 30, tzinfo=tz)  # noqa: E731
    scheduled = datetime(2026, 5, 4, 9, 0, tzinfo=tz).timestamp()

    assert daily_post_due(at(8, 59), 9, 0, 0) is None  # not yet
    assert daily_post_due(at(9, 0), 9, 0, 0) == scheduled  # on time
    assert daily_post_due(at(9, 12), 9, 0, 0) == scheduled  # a late tick still posts
    assert daily_post_due(at(9, 12), 9, 0, scheduled + 30) is None  # already posted since
    assert daily_post_due(at(9, 12), 9, 0, scheduled - 86_400) == scheduled  # yesterday's post does not count
    assert daily_post_due(at(14, 0), 9, 0, 0) is None  # bot was down for hours: no stale post


def _pulse_cog(tmp_path: Path):
    from communitypulse.communitypulse import CommunityPulse

    config = make_config(tmp_path, members={}, last_flush_at=0, enabled=True)
    cog = object.__new__(CommunityPulse)
    cog.config = config
    cog._pending = {}
    cog._write_lock = asyncio.Lock()
    from collections import defaultdict

    cog._pending = defaultdict(dict)
    cog._now = lambda: 1_000
    return cog, config


def test_erasure_during_a_flush_is_not_undone_by_the_flush(tmp_path) -> None:
    cog, config = _pulse_cog(tmp_path)
    guild = SimpleNamespace(id=1, get_member=lambda _id: None, default_role=None)
    original_write = cog._write_pending

    async def slow_write(target, pending):
        await asyncio.sleep(0.05)  # the erasure request arrives while the flush is mid-write
        return await original_write(target, pending)

    cog._write_pending = slow_write

    async def scenario():
        cog._pending[1][42] = {"count": 3, "first_at": 10, "last_at": 20}

        async def erase_soon():
            await asyncio.sleep(0.01)
            await cog.red_delete_data_for_user(requester="user", user_id=42)

        await asyncio.gather(cog._flush_guild(guild), erase_soon())
        return await config.guild_from_id(1).members()

    assert "42" not in asyncio.run(scenario())


def test_failed_flush_restores_counts(tmp_path) -> None:
    cog, _config = _pulse_cog(tmp_path)
    guild = SimpleNamespace(id=1)

    async def boom(_guild, _pending):
        raise OSError("disk full")

    cog._write_pending = boom

    async def scenario():
        cog._pending[1][7] = {"count": 2, "first_at": 5, "last_at": 6}
        with pytest.raises(OSError, match="disk full"):
            await cog._flush_guild(guild)
        cog._pending[1][7]["count"] += 1  # a message arrived meanwhile
        return cog._pending[1][7]

    assert asyncio.run(scenario()) == {"count": 3, "first_at": 5, "last_at": 6}
