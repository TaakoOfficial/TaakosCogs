# ruff: noqa: E501
"""Interactive dashboard for Flipper."""

from __future__ import annotations

import html
import random
from typing import TYPE_CHECKING, Any

from .dashboard_kit import DashboardKit, dashboard_page

if TYPE_CHECKING:
    import discord


class DashboardIntegration(DashboardKit):
    """A dashboard-native coin toss for this stateless utility cog."""

    @dashboard_page(name=None, description="Flip a coin from the dashboard.", methods=("GET", "POST"))
    async def dashboard_page(self, user: discord.User, guild: discord.Guild, **kwargs: Any):
        result = None
        notices = []
        if kwargs.get("method", "GET").upper() == "POST":
            result = random.choice(("Heads", "Tails"))
            notices.append({"message": f"The coin landed on {result}.", "category": "success"})
        side = result or "Ready"
        symbol = "🪙" if result is None else ("👑" if result == "Heads" else "🦅")
        csrf = self.dashboard_csrf(kwargs)
        source = f"""<section class="flip-dash"><style>.flip-dash{{text-align:center;max-width:680px;margin:auto}}.flip-dash .coin{{font-size:5rem;margin:1rem}}.flip-dash .card{{border:1px solid rgba(127,127,127,.3);border-radius:1rem;padding:2rem}}.flip-dash h3{{font-size:2rem}}</style><h2>Flipper</h2><p>A quick, fair 50/50 toss for <strong>{html.escape(guild.name)}</strong>. Flipper has no server settings or stored history.</p><div class="card"><div class="coin">{symbol}</div><h3>{side}</h3><form method="POST">{csrf}<button class="btn btn-primary btn-lg">Flip the Coin</button></form></div></section>"""
        return {"status": 0, "notifications": notices, "web_content": {"source": source, "expanded": True}}
