"""Shared plumbing for the small per-cog Red-Dashboard pages.

CANONICAL SOURCE. Cogs install independently through Red Downloader, so every cog that uses
this module carries a byte-identical copy at ``<cog>/dashboard_kit.py``. Edit only this file,
then run ``python scripts/sync_shared.py``. ``tests/test_shared_sync.py`` fails if a copy drifts.

Before this module existed, each cog pasted its own prefixed copy of these helpers
(``_ds_csrf``, ``_cd_csrf`` ...) and the permission check had drifted into ten spellings. There
is now one implementation, with one test, for: registering with the dashboard, the manage-server
permission check, reading submitted form data, and the CSRF hidden input.
"""

from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any

from redbot.core import commands

if TYPE_CHECKING:
    from collections.abc import Callable

    import discord

__all__ = ["DashboardKit", "dashboard_page"]


def dashboard_page(*args: Any, **kwargs: Any) -> Callable[[Callable], Callable]:
    """Mark a method as a dashboard page without importing the dashboard cog."""

    def decorator(func: Callable) -> Callable:
        func.__dashboard_decorator_params__ = (args, kwargs)
        return func

    return decorator


class DashboardKit:
    """Mixin: dashboard registration plus the helpers every settings page needs."""

    @commands.Cog.listener()
    async def on_dashboard_cog_add(self, dashboard_cog: commands.Cog) -> None:
        handler = dashboard_cog.rpc.third_parties_handler
        try:
            handler.add_third_party(self, overwrite=True)
        except TypeError:
            handler.add_third_party(self)

    async def dashboard_can_manage(self, user: discord.User, guild: discord.Guild) -> bool:
        """Bot owner, a Red admin, or someone with Manage Server in this guild."""
        member = guild.get_member(user.id)
        return bool(
            user.id in getattr(self.bot, "owner_ids", set())  # type: ignore[attr-defined]
            or (member and await self.bot.is_admin(member))  # type: ignore[attr-defined]
            or (member and member.guild_permissions.manage_guild)
        )

    @staticmethod
    def dashboard_form(kwargs: dict[str, Any]) -> Any:
        """The submitted form (or JSON) payload from the dashboard request."""
        data = kwargs.get("data") or {}
        return (data.get("form") or data.get("json") or {}) if isinstance(data, dict) else data

    @staticmethod
    def dashboard_value(form: Any, key: str, default: str = "") -> str:
        """One submitted field as a string; list values collapse to their first item."""
        value = form.get(key, default) if hasattr(form, "get") else default
        if isinstance(value, (list, tuple)):
            value = value[0] if value else default
        return default if value is None else str(value)

    @staticmethod
    def dashboard_csrf(kwargs: dict[str, Any]) -> str:
        """The hidden CSRF input, or an empty string when the dashboard sent no token."""
        token = kwargs.get("csrf_token")
        if not isinstance(token, (tuple, list)) or len(token) != 2:
            return ""
        return f'<input type="hidden" name="csrf_token" value="{html.escape(str(token[1]), quote=True)}">'
