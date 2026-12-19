"""DeepDelve cross-player operations must serialise with each player's own actions."""

from __future__ import annotations

import asyncio

from deepdelve.deepdelve import DeepDelve


def make_cog() -> DeepDelve:
    cog = object.__new__(DeepDelve)
    cog._locks = {}
    cog._guild_locks = {}
    return cog


def test_locked_waits_for_a_players_own_action() -> None:
    cog = make_cog()
    order: list[str] = []

    async def scenario() -> None:
        async def own_action() -> None:
            async with cog._lock_for(1, 20):
                order.append("action-start")
                await asyncio.sleep(0.05)
                order.append("action-end")

        async def auction_sale() -> None:
            await asyncio.sleep(0.01)
            async with cog._locked(1, 10, 20):
                order.append("sale")

        await asyncio.gather(own_action(), auction_sale())

    asyncio.run(scenario())
    assert order == ["action-start", "action-end", "sale"]


def test_opposing_cross_player_operations_do_not_deadlock() -> None:
    cog = make_cog()

    async def scenario() -> int:
        done = 0

        async def op(a: int, b: int) -> None:
            nonlocal done
            async with cog._locked(1, a, b):
                await asyncio.sleep(0.01)
                done += 1

        await asyncio.wait_for(
            asyncio.gather(*(op(10, 20) if i % 2 else op(20, 10) for i in range(20))),
            timeout=5,
        )
        return done

    assert asyncio.run(scenario()) == 20


def test_same_player_twice_does_not_self_deadlock() -> None:
    cog = make_cog()

    async def scenario() -> None:
        async with cog._locked(1, 10, 10):
            pass

    asyncio.run(asyncio.wait_for(scenario(), timeout=2))


def test_refresh_profile_replaces_stale_contents_in_place() -> None:
    cog = make_cog()

    async def fake_get(_guild_id: int, _user_id: int) -> dict:
        return {"gold": 5, "inventory": []}

    cog._get_profile = fake_get
    stale = {"gold": 999, "stale": True}

    async def scenario() -> dict:
        return await cog._refresh_profile(stale, 1, 10)

    result = asyncio.run(scenario())
    assert result is stale
    assert stale == {"gold": 5, "inventory": []}
