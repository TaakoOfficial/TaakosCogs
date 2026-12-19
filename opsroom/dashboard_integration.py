# ruff: noqa: E501
"""Purpose-built dashboard for OpsRoom."""

from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any

from redbot.core import commands

from .dashboard_kit import DashboardKit, dashboard_page

if TYPE_CHECKING:
    import discord


class DashboardIntegration(DashboardKit):
    @dashboard_page(name=None, description="Configure incident response channels and inspect status.", methods=("GET", "POST"))
    async def dashboard_page(self, user: discord.User, guild: discord.Guild, **kwargs: Any):
        if not await self.dashboard_can_manage(user, guild):
            return {"status": 1, "error_title": "Insufficient Permissions", "error_message": "Manage Server is required."}
        notices = []
        if kwargs.get("method", "GET").upper() == "POST":
            form = self.dashboard_form(kwargs)
            try:
                await self._op_save(guild, form)
            except (commands.CommandError, ValueError) as error:
                notices.append({"message": str(error), "category": "error"})
            else:
                notices.append({"message": "OpsRoom settings saved.", "category": "success"})
        settings = await self.config.guild(guild).all()
        active = sum(item.get("status") != "resolved" for item in settings["incidents"].values())
        source = f"""<section class="op"><style>{self._op_css()}</style><h2>OpsRoom</h2><p>Incident response for <strong>{html.escape(guild.name)}</strong>.</p><div class="grid"><div class="card"><b>{active}</b><br>active incidents</div><div class="card"><b>{len(settings["incidents"])}</b><br>total incidents</div></div><form method="POST" class="card">{self.dashboard_csrf(kwargs)}<div class="grid"><label>Incident category<select name="category_id">{self._op_options(guild.categories, settings["category_id"], "Server root")}</select></label><label>Archive category<select name="archive_category_id">{self._op_options(guild.categories, settings["archive_category_id"], "Do not move")}</select></label><label>Response role<select name="response_role_id">{self._op_options(guild.roles, settings["response_role_id"], "Manage Channels only", "@")}</select></label><label>Stakeholder update channel<select name="update_channel_id">{self._op_options(guild.text_channels, settings["update_channel_id"], "Disabled", "#")}</select></label></div><button class="btn btn-primary">Save OpsRoom Settings</button></form></section>"""
        return {"status": 0, "notifications": notices, "web_content": {"source": source, "expanded": True}}

    async def _op_save(self, guild, form):
        conf = self.config.guild(guild)
        await conf.category_id.set(self._op_id(guild, form, "category_id", "category"))
        await conf.archive_category_id.set(self._op_id(guild, form, "archive_category_id", "category"))
        await conf.response_role_id.set(self._op_id(guild, form, "response_role_id", "role"))
        await conf.update_channel_id.set(self._op_id(guild, form, "update_channel_id", "text"))

    @classmethod
    def _op_id(cls, guild, form, key, kind):
        raw = cls.dashboard_value(form, key)
        if not raw:
            return None
        try:
            item_id = int(raw)
        except ValueError as error:
            raise commands.BadArgument("Choose a valid Discord item.") from error
        item = guild.get_role(item_id) if kind == "role" else guild.get_channel(item_id)
        if not item:
            raise commands.BadArgument("Choose a valid Discord item.")
        return item_id

    @staticmethod
    def _op_options(items, selected, empty, prefix=""):
        return f'<option value="">{empty}</option>' + "".join(
            f'<option value="{item.id}"{" selected" if item.id == selected else ""}>{prefix}{html.escape(item.name)}</option>'
            for item in items
            if getattr(item, "name", None)
        )

    @staticmethod
    def _op_css():
        return ".op .card{border:1px solid rgba(127,127,127,.3);border-radius:.65rem;padding:1rem;margin-bottom:1rem}.op .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:1rem}.op label{display:flex;flex-direction:column;gap:.3rem}.op select{padding:.55rem;background:var(--background,#202225);color:var(--text,#fff);border:1px solid rgba(127,127,127,.35);border-radius:.35rem}"
