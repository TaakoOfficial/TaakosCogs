"""Contract tests for shared/dashboard_kit.py (the helpers 17 cogs used to copy-paste)."""

from __future__ import annotations

import asyncio
import importlib
from types import SimpleNamespace

import pytest

from shared.dashboard_kit import DashboardKit

OWNER = 1
KIT_COGS = [
    "accessreview",
    "communitydigest",
    "communitypulse",
    "datasteward",
    "eventcheckin",
    "forumflow",
    "linksentinel",
    "opsroom",
    "sponsorsync",
    "staffops",
    "fable",
    "fivemstatus",
    "paranoia",
    "randomweather",
    "repboard",
    "reviewhub",
    "slashlink",
]


class Bot:
    owner_ids = frozenset({OWNER})

    async def is_admin(self, member) -> bool:
        return member.admin


def member(*, admin: bool = False, manage: bool = False):
    return SimpleNamespace(admin=admin, guild_permissions=SimpleNamespace(manage_guild=manage))


def can_manage(user_id: int, who) -> bool:
    kit = SimpleNamespace(bot=Bot())
    guild = SimpleNamespace(get_member=lambda _id: who)
    return asyncio.run(DashboardKit.dashboard_can_manage(kit, SimpleNamespace(id=user_id), guild))


def test_permission_matrix() -> None:
    assert can_manage(OWNER, None)  # bot owner needs no membership
    assert can_manage(2, member(admin=True))
    assert can_manage(2, member(manage=True))
    assert not can_manage(2, member())
    assert not can_manage(2, None)  # not in the guild


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({"data": {"form": {"a": 1}}}, {"a": 1}),
        ({"data": {"json": {"b": 2}}}, {"b": 2}),
        ({"data": {}}, {}),
        ({}, {}),
        ({"data": [1, 2]}, [1, 2]),
    ],
)
def test_form_extraction(kwargs, expected) -> None:
    assert DashboardKit.dashboard_form(kwargs) == expected


@pytest.mark.parametrize(
    ("form", "expected"),
    [({"a": "x"}, "x"), ({"a": ["x", "y"]}, "x"), ({"a": []}, ""), ({"a": None}, ""), ({}, ""), (None, ""), ({"a": 5}, "5")],
)
def test_value_extraction(form, expected) -> None:
    assert DashboardKit.dashboard_value(form, "a") == expected


def test_csrf_input_is_escaped_and_optional() -> None:
    assert DashboardKit.dashboard_csrf({}) == ""
    assert DashboardKit.dashboard_csrf({"csrf_token": ("n",)}) == ""
    assert DashboardKit.dashboard_csrf({"csrf_token": "not-a-pair"}) == ""
    rendered = DashboardKit.dashboard_csrf({"csrf_token": ("name", 'a"><script>')})
    assert "<script>" not in rendered
    assert 'name="csrf_token"' in rendered


@pytest.mark.parametrize("cog", KIT_COGS)
def test_adopters_use_the_kit(cog: str) -> None:
    module = importlib.import_module(f"{cog}.dashboard_integration")
    integration = module.DashboardIntegration
    assert issubclass(integration, importlib.import_module(f"{cog}.dashboard_kit").DashboardKit)
    # No private copy of the helpers is left behind to drift again.
    leftovers = [name for name in vars(integration) if name.endswith(("_can_manage", "_csrf")) and name != "dashboard_csrf"]
    assert leftovers == []
