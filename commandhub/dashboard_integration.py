"""Dashboard scaffold that delegates all mutations to CommandHub services."""

from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any

from .dashboard_kit import DashboardKit, dashboard_page

if TYPE_CHECKING:
    import discord


class DashboardIntegration(DashboardKit):
    @dashboard_page(name=None, description="Configure command hubs.", methods=("GET",))
    async def dashboard_page(self, user: discord.User, guild: discord.Guild, **kwargs: Any) -> dict[str, Any]:
        member = guild.get_member(user.id)
        if not member or not (member.guild_permissions.manage_guild or user.id in self.bot.owner_ids):
            return {
                "status": 1,
                "error_title": "Insufficient Permissions",
                "error_message": "Manage Server is required.",
            }
        hubs = await self.list_hubs_service(guild.id)
        rows = (
            "".join(
                f"<tr><td><code>/{html.escape(hub.name)}</code></td><td>{html.escape(hub.title)}</td>"
                f"<td>{sum(len(category.commands) for category in hub.categories.values())}</td>"
                f"<td>{'Enabled' if hub.enabled else 'Disabled'}</td></tr>"
                for hub in hubs
            )
            or '<tr><td colspan="4">No hubs configured.</td></tr>'
        )
        source = (
            "<h2>CommandHub</h2><p>Hub inventory and sync state. Mutating dashboard routes can call the public "
            "CommandHub service methods documented in the cog README.</p><table class='table'><thead><tr>"
            f"<th>Command</th><th>Title</th><th>Commands</th><th>State</th></tr></thead><tbody>{rows}</tbody></table>"
        )
        return {"status": 0, "web_content": {"source": source, "expanded": True}}
