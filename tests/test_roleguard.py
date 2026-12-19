"""Contract tests for shared/roleguard.py."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from shared.roleguard import assignability_problem


class Role:
    def __init__(self, position: int, *, default: bool = False, managed: bool = False) -> None:
        self.position = position
        self._default = default
        self.managed = managed

    def is_default(self) -> bool:
        return self._default

    def __ge__(self, other: Role) -> bool:
        return self.position >= other.position


def bot(top: int = 10, *, manage_roles: bool = True):
    return SimpleNamespace(top_role=Role(top), guild_permissions=SimpleNamespace(manage_roles=manage_roles))


@pytest.mark.parametrize(
    ("me", "role", "fragment"),
    [
        (None, Role(1), "not a member"),
        (bot(), Role(0, default=True), "@everyone"),
        (bot(), Role(1, managed=True), "integration"),
        (bot(manage_roles=False), Role(1), "Manage Roles"),
        (bot(top=5), Role(5), "below my highest"),
        (bot(top=5), Role(9), "below my highest"),
    ],
)
def test_reports_why_a_role_cannot_be_assigned(me, role, fragment) -> None:
    assert fragment in assignability_problem(me, role)


def test_ordinary_lower_role_is_assignable() -> None:
    assert assignability_problem(bot(top=10), Role(3)) is None
