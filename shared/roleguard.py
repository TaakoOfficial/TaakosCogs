"""One answer to "can this bot hand out that role?".

CANONICAL SOURCE. Cogs install independently through Red Downloader, so every cog that uses
this module carries a byte-identical copy at ``<cog>/roleguard.py``. Edit only this file,
then run ``python scripts/sync_shared.py``. ``tests/test_shared_sync.py`` fails if a copy drifts.

Cogs that store a role id for later (event rewards, sponsor tiers, level rewards) each checked a
different subset of the rules: some forgot ``@everyone``, some forgot integration-managed roles,
none checked that the bot has Manage Roles. The result was a role that saved fine and then failed
silently every time it was granted. Validate with this when the role is *configured*.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import discord

__all__ = ["assignability_problem"]


def assignability_problem(me: discord.Member | None, role: discord.Role) -> str | None:
    """Return why the bot cannot assign ``role`` (shown to staff), or ``None`` when it can."""
    if me is None:
        return "I am not a member of this server."
    if role.is_default():
        return "@everyone cannot be assigned as a role."
    if role.managed:
        return "That role is managed by an integration and cannot be assigned."
    if not me.guild_permissions.manage_roles:
        return "I need the Manage Roles permission to assign that role."
    if role >= me.top_role:
        return "That role must be below my highest role."
    return None
