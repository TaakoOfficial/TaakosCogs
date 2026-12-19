"""Helpers for ``discord.ext.tasks`` loops that visit every guild.

CANONICAL SOURCE. Cogs install independently through Red Downloader, so every cog that uses
this module carries a byte-identical copy at ``<cog>/guild_pass.py``. Edit only this file,
then run ``python scripts/sync_shared.py``. ``tests/test_shared_sync.py`` fails if a copy drifts.

A ``tasks.loop`` ends silently on any exception it does not reconnect on, so one guild with bad
data used to stop the work for every guild until the cog was reloaded. ``each_guild`` isolates
each guild; ``restart_later`` revives a loop that died anyway (``@loop.error`` runs while the
task still counts as running, so restarting from inside it does nothing).
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Any, TypeVar

if TYPE_CHECKING:
    import logging
    from collections.abc import Awaitable, Callable, Iterable

    from discord.ext import tasks

__all__ = ["each_guild", "restart_later"]

T = TypeVar("T")


async def each_guild(
    items: Iterable[T],
    fn: Callable[[T], Awaitable[Any]],
    *,
    log: logging.Logger,
    what: str,
) -> int:
    """Run ``fn`` for every item, logging and skipping any that raise. Returns the failure count.

    ``asyncio.CancelledError`` is never swallowed, so unloading the cog still stops the loop.
    """
    failures = 0
    for item in list(items):
        try:
            await fn(item)
        except Exception:
            failures += 1
            log.exception("%s failed for %s; continuing with the next one", what, getattr(item, "id", item))
    return failures


def restart_later(loop: tasks.Loop, log: logging.Logger, *, delay: float = 60.0) -> None:
    """Schedule ``loop`` to start again after ``delay`` seconds unless it is running or cancelled.

    Call this from the loop's ``@loop.error`` handler.
    """

    async def revive() -> None:
        await asyncio.sleep(delay)
        if not loop.is_running() and not loop.is_being_cancelled():
            log.warning("Restarting loop %s after an error", getattr(loop.coro, "__name__", loop))
            loop.start()

    task = asyncio.get_running_loop().create_task(revive())
    task.add_done_callback(lambda finished: finished.cancelled() or finished.exception())
