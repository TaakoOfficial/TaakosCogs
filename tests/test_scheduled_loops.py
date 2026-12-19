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
