"""Locked, atomic store for a Red Config collection kept as one dict per guild.

CANONICAL SOURCE. Cogs install independently through Red Downloader, so every cog that uses
this module carries a byte-identical copy at ``<cog>/locked_store.py``. Edit only this file,
then run ``python scripts/sync_shared.py``. ``tests/test_shared_sync.py`` fails if a copy drifts.

Why it exists: reading a whole dict, awaiting Discord, then writing the stale dict back loses
concurrent updates and hands out duplicate ids. This module makes the safe pattern the only
pattern: ``edit`` takes a *synchronous* function, so Discord can never be awaited while the
lock is held. Mutate inside the function, return a plain result, then talk to Discord after
``edit`` returns.

    def rsvp(tx):
        event = tx.items["7"]
        event["attendees"][str(user_id)] = {"status": "going"}
        return dict(event)

    event = await store.edit(guild.id, rsvp)   # lock released here
    await channel.send(...)                    # Discord stays outside the lock
"""

from __future__ import annotations

import asyncio
import copy
import inspect
from typing import TYPE_CHECKING, Any, TypeVar

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = ["LockedStore", "MissingError", "Tx"]

T = TypeVar("T")


class MissingError(KeyError):
    """Raised by ``LockedStore.update`` when the key does not exist."""


class Tx:
    """The collection as seen inside one ``edit`` call. Valid only inside that call."""

    __slots__ = ("_counter", "_next", "items")

    def __init__(self, items: dict[str, Any], counter: int) -> None:
        self.items = items
        self._counter = counter
        self._next: int | None = None

    def new_id(self) -> int:
        """Allocate the next id, never reusing an existing key or a previously issued id."""
        if self._next is None:
            numeric = [int(key) for key in self.items if str(key).isdigit()]
            self._next = max(self._counter, max(numeric, default=0) + 1)
        issued = self._next
        self._next += 1
        return issued

    @property
    def issued_ids(self) -> bool:
        return self._next is not None


class LockedStore:
    """One guild-scoped dict in Config, with a per-guild lock and atomic edits.

    ``config`` is any Red ``Config`` (or object with ``guild_from_id`` and ``all_guilds``).
    ``key`` is the Config value that holds the dict. ``counter`` optionally names an existing
    Config value holding the next id, so ids continue from legacy data.
    """

    def __init__(self, config: Any, key: str, *, counter: str | None = None) -> None:
        self._config = config
        self._key = key
        self._counter = counter
        self._locks: dict[int, asyncio.Lock] = {}

    def _lock(self, scope: int) -> asyncio.Lock:
        return self._locks.setdefault(scope, asyncio.Lock())

    def _group(self, scope: int) -> Any:
        return self._config.guild_from_id(scope)

    async def read(self, scope: int) -> dict[str, Any]:
        """Return a deep-copied snapshot. Mutating it changes nothing and it takes no lock."""
        return copy.deepcopy(await getattr(self._group(scope), self._key)())

    async def edit(self, scope: int | None, fn: Callable[[Tx], T]) -> T | dict[int, T]:
        """Run the synchronous ``fn(tx)`` atomically and return its result.

        - ``fn`` works on a deep copy. The copy is written back once, and only if it changed
          or an id was issued. If ``fn`` raises, nothing is written and the error propagates.
        - Calls for the same guild run one at a time, in order. Different guilds run in parallel.
        - ``fn`` must be a plain function. A coroutine function (or one returning an awaitable)
          raises ``TypeError`` so that no await can happen under the lock.
        - ``scope=None`` runs ``fn`` once for every guild that has stored data and returns
          ``{guild_id: result}``. Use it for loops and for Red's data deletion.
        """
        if inspect.iscoroutinefunction(fn):
            raise TypeError("LockedStore.edit needs a synchronous function; do Discord work after it returns.")
        if scope is None:
            return {guild_id: await self._edit_one(guild_id, fn) for guild_id in await self._config.all_guilds()}
        return await self._edit_one(scope, fn)

    async def _edit_one(self, scope: int, fn: Callable[[Tx], T]) -> T:
        async with self._lock(scope):
            group = self._group(scope)
            stored = await getattr(group, self._key)()
            counter = int(await getattr(group, self._counter)()) if self._counter else 1
            working = copy.deepcopy(stored)
            tx = Tx(working, counter)
            result = fn(tx)
            if inspect.isawaitable(result):
                if inspect.iscoroutine(result):
                    result.close()
                raise TypeError("LockedStore.edit's function returned an awaitable; it must be synchronous.")
            if tx.issued_ids and self._counter:
                # Counter first: a crash between the writes leaves a gap, never a duplicate id.
                await getattr(group, self._counter).set(tx._next)
            if working != stored:
                await getattr(group, self._key).set(working)
            return result

    async def update(self, scope: int, key: str | int, fn: Callable[[dict[str, Any]], Any]) -> dict[str, Any]:
        """Mutate one record under the lock and return a snapshot of it afterwards.

        Raises ``MissingError`` if the key does not exist. The common single-record case.
        """

        def apply(tx: Tx) -> dict[str, Any]:
            record = tx.items.get(str(key))
            if record is None:
                raise MissingError(str(key))
            fn(record)
            return copy.deepcopy(record)

        return await self.edit(scope, apply)  # type: ignore[return-value]

    async def add(self, scope: int, make: Callable[[int], dict[str, Any]]) -> dict[str, Any]:
        """Allocate an id, store ``make(id)`` under ``str(id)`` and return a snapshot of it."""

        def apply(tx: Tx) -> dict[str, Any]:
            new_id = tx.new_id()
            record = make(new_id)
            tx.items[str(new_id)] = record
            return copy.deepcopy(record)

        return await self.edit(scope, apply)  # type: ignore[return-value]
