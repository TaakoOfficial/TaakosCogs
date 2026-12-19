"""EventCheckin behaviour that depends on atomic read-modify-write of the events dict."""

from __future__ import annotations

import asyncio
import random
import uuid
import weakref
from types import SimpleNamespace
from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, MagicMock

import discord
from redbot.core import Config, _drivers
from redbot.core import config as config_module

from eventcheckin.eventcheckin import EventCheckin
from eventcheckin.locked_store import LockedStore

if TYPE_CHECKING:
    from pathlib import Path

NOW = 1_700_000_000
GUILD_ID = 5


def make_cog(tmp_path: Path) -> EventCheckin:
    driver = _drivers.get_driver("PyTest", str(random.randint(1, 999999)), data_path_override=tmp_path / uuid.uuid4().hex)
    config_module._config_cache = weakref.WeakValueDictionary()
    config = Config(cog_name="PyTest", unique_identifier=driver.unique_cog_identifier, driver=driver, force_registration=True)
    config.register_guild(events={}, next_event_id=1, checkin_early_minutes=30, checkin_late_minutes=30, reminder_minutes=60)
    cog = EventCheckin.__new__(EventCheckin)
    cog.config = config
    cog.store = LockedStore(config, "events", counter="next_event_id")
    cog._now = lambda: NOW
    cog._refresh = AsyncMock()
    return cog


def interaction(user_id: int, message_id: int = 900) -> MagicMock:
    user = MagicMock(spec=discord.Member)
    user.id = user_id
    item = MagicMock()
    item.guild = SimpleNamespace(id=GUILD_ID)
    item.message = SimpleNamespace(id=message_id)
    item.user = user
    item.response.send_message = AsyncMock()
    return item


def replies(item: MagicMock) -> str:
    return item.response.send_message.await_args.args[0]


def test_concurrent_rsvps_never_exceed_capacity(tmp_path) -> None:
    cog = make_cog(tmp_path)

    async def scenario():
        event = await cog.create_draft_service(
            SimpleNamespace(id=GUILD_ID), actor_id=1, starts_at=NOW + 7200, capacity=3, title="Cap"
        )
        await cog._mutate(
            SimpleNamespace(id=GUILD_ID),
            event["event_id"],
            lambda e: e.update(status="open", message_id=900),
        )
        await asyncio.gather(*(cog.handle_button(interaction(100 + i), "rsvp") for i in range(12)))
        return await cog.store.read(GUILD_ID)

    events = asyncio.run(scenario())
    statuses = [record["status"] for record in events["1"]["attendees"].values()]
    assert statuses.count("going") == 3
    assert statuses.count("waitlist") == 9


def test_withdraw_promotes_waitlist_and_checkin_needs_rsvp(tmp_path) -> None:
    cog = make_cog(tmp_path)

    async def scenario():
        guild = SimpleNamespace(id=GUILD_ID)
        event = await cog.create_draft_service(guild, actor_id=1, starts_at=NOW + 60, capacity=1, title="Cap")
        await cog._mutate(guild, event["event_id"], lambda e: e.update(status="open", message_id=900))
        first, second = interaction(1), interaction(2)
        await cog.handle_button(first, "rsvp")
        await cog.handle_button(second, "rsvp")
        await cog.handle_button(first, "withdraw")
        stranger = interaction(3)
        await cog.handle_button(stranger, "checkin")
        await cog.handle_button(second, "checkin")
        return replies(first), replies(stranger), replies(second), await cog.store.read(GUILD_ID)

    withdrew, stranger, checked, events = asyncio.run(scenario())
    assert "promoted" in withdrew
    assert "confirmed RSVP" in stranger
    assert "checked in" in checked
    assert events["1"]["attendees"]["2"]["status"] == "checked_in"


def test_reminder_claim_survives_concurrent_rsvp(tmp_path) -> None:
    cog = make_cog(tmp_path)
    sent: list[str] = []

    async def scenario():
        guild = SimpleNamespace(id=GUILD_ID)
        channel = MagicMock(spec=discord.TextChannel)

        async def send(text, **_kwargs):
            # An RSVP lands while the reminder is being posted; the loop must not erase it.
            await cog.handle_button(interaction(42), "rsvp")
            sent.append(text)

        channel.send = send
        guild.get_channel = lambda _id: channel
        event = await cog.create_draft_service(guild, actor_id=1, starts_at=NOW + 600, capacity=0, title="Soon")
        await cog._mutate(guild, event["event_id"], lambda e: e.update(status="open", message_id=900, channel_id=1))
        await cog._send_due_reminders(guild)
        await cog._send_due_reminders(guild)  # second pass must not re-send
        return await cog.store.read(GUILD_ID)

    events = asyncio.run(scenario())
    assert len(sent) == 1
    assert events["1"]["reminder_sent_at"] == NOW
    assert "42" in events["1"]["attendees"]


def test_erasure_removes_user_and_promotes(tmp_path) -> None:
    cog = make_cog(tmp_path)

    async def scenario():
        guild = SimpleNamespace(id=GUILD_ID)
        event = await cog.create_draft_service(guild, actor_id=9, starts_at=NOW + 7200, capacity=1, title="Cap")
        await cog._mutate(guild, event["event_id"], lambda e: e.update(status="open", message_id=900))
        await cog.handle_button(interaction(1), "rsvp")
        await cog.handle_button(interaction(2), "rsvp")
        await cog.red_delete_data_for_user(requester="owner", user_id=1)
        await cog.red_delete_data_for_user(requester="owner", user_id=9)
        return await cog.store.read(GUILD_ID)

    events = asyncio.run(scenario())
    assert "1" not in events["1"]["attendees"]
    assert events["1"]["attendees"]["2"]["status"] == "going"
    assert events["1"]["created_by"] is None
