"""Contract tests for shared/dashboard_kit.py (the helpers 17 cogs used to copy-paste)."""

from __future__ import annotations

import asyncio
import importlib
import json
from pathlib import Path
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


def member(*, admin: bool = False, **permissions: bool):
    return SimpleNamespace(admin=admin, guild_permissions=SimpleNamespace(**{"manage_guild": False, **permissions}))


def can_manage(user_id: int, who, *, kit=DashboardKit, guild_owner: int = 99) -> bool:
    instance = kit.__new__(kit)
    instance.bot = Bot()
    guild = SimpleNamespace(get_member=lambda _id: who, owner_id=guild_owner)
    return asyncio.run(instance.dashboard_can_manage(SimpleNamespace(id=user_id), guild))


def test_permission_matrix() -> None:
    assert can_manage(OWNER, None)  # bot owner needs no membership
    assert can_manage(2, member(admin=True))
    assert can_manage(2, member(manage_guild=True))
    assert not can_manage(2, member())
    assert not can_manage(2, None)  # not in the guild


def test_narrower_permission_and_guild_owner_are_configurable() -> None:
    class RolesOnly(DashboardKit):
        dashboard_manage_permission = "manage_roles"

    class OwnerTrusted(DashboardKit):
        dashboard_allow_guild_owner = True

    assert can_manage(2, member(manage_roles=True), kit=RolesOnly)
    assert not can_manage(2, member(manage_guild=True), kit=RolesOnly)  # Manage Server is not enough
    assert can_manage(99, None, kit=OwnerTrusted, guild_owner=99)
    assert not can_manage(99, None, kit=DashboardKit, guild_owner=99)  # default does not trust the owner by id


def test_member_access_returns_the_member_and_the_verdict() -> None:
    instance = DashboardKit.__new__(DashboardKit)
    instance.bot = Bot()
    who = member(manage_guild=True)
    guild = SimpleNamespace(get_member=lambda _id: who, owner_id=99)
    assert asyncio.run(instance.dashboard_member_access(SimpleNamespace(id=2), guild)) == (who, True)
    absent = SimpleNamespace(get_member=lambda _id: None, owner_id=99)
    assert asyncio.run(instance.dashboard_member_access(SimpleNamespace(id=2), absent)) == (None, False)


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


KIT_COGS = json.loads((Path(__file__).parents[1] / "shared" / "manifest.json").read_text(encoding="utf-8"))["dashboard_kit.py"]


@pytest.mark.parametrize("cog", KIT_COGS)
def test_adopters_use_the_kit(cog: str) -> None:
    module = importlib.import_module(f"{cog}.dashboard_integration")
    integration = module.DashboardIntegration
    assert issubclass(integration, importlib.import_module(f"{cog}.dashboard_kit").DashboardKit)
    # No private copy of the helpers is left behind to drift again.
    leftovers = [
        name for name in vars(integration) if name.endswith(("_can_manage", "_csrf")) and not name.startswith("dashboard_")
    ]
    assert leftovers == []
