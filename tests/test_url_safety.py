"""Contract tests for shared/url_safety.py and its adopters."""

from __future__ import annotations

import asyncio

import aiohttp
import pytest
from aiohttp import web

from shared import url_safety
from shared.url_safety import (
    URLSafetyError,
    fetch_public_bytes,
    probe_public,
    probe_tls_expiry,
    public_client_session,
    validate_public_http_url,
)

TIMEOUT = aiohttp.ClientTimeout(total=5)


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1/",
        "http://localhost/x",
        "http://10.0.0.5:30120/info.json",
        "http://169.254.169.254/latest/meta-data",
        "http://[::1]/",
        "http://printer.local/",
        "ftp://example.com/",
        "https://user:pw@example.com/",
        "http:///nohost",
        "http://example.com:99999/",
    ],
)
def test_rejects_unsafe_urls(url: str) -> None:
    with pytest.raises(URLSafetyError):
        validate_public_http_url(url)


def test_accepts_public_url() -> None:
    assert validate_public_http_url("https://8.8.8.8/x") == "https://8.8.8.8/x"


def test_session_resolver_rejects_private_resolution(monkeypatch) -> None:
    async def scenario() -> None:
        resolver = url_safety.PublicNetworkResolver()

        async def fake(host, port=0, family=0):
            return [{"host": "10.1.2.3", "port": port}]

        monkeypatch.setattr(resolver._resolver, "resolve", fake)
        with pytest.raises(OSError, match="private"):
            await resolver.resolve("rebind.example.com", 80)

    asyncio.run(scenario())


def test_redirect_to_private_host_is_blocked(monkeypatch) -> None:
    """A public-looking URL that redirects to an internal address must not be followed."""

    async def scenario() -> None:
        async def redirect(_request):
            raise web.HTTPFound("http://127.0.0.1:1/secret")

        app = web.Application()
        app.router.add_get("/", redirect)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        # The test server is loopback; allow only the first hop so the redirect is what is tested.
        real = url_safety.validate_public_http_url
        calls: list[str] = []

        def fake(url: str) -> str:
            calls.append(url)
            return url if len(calls) == 1 else real(url)

        monkeypatch.setattr(url_safety, "validate_public_http_url", fake)
        try:
            async with aiohttp.ClientSession() as session:
                with pytest.raises(URLSafetyError):
                    await probe_public(session, f"http://127.0.0.1:{port}/", timeout=TIMEOUT)
                with pytest.raises(URLSafetyError):
                    await fetch_public_bytes(session, f"http://127.0.0.1:{port}/", max_bytes=10, timeout=TIMEOUT)
        finally:
            await runner.cleanup()

    asyncio.run(scenario())


def test_probe_public_returns_status_without_reading_body(monkeypatch) -> None:
    async def scenario() -> None:
        async def ok(_request):
            return web.Response(text="x" * 10_000, status=200)

        app = web.Application()
        app.router.add_get("/", ok)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        monkeypatch.setattr(url_safety, "validate_public_http_url", lambda url: url)
        try:
            async with aiohttp.ClientSession() as session:
                status, final = await probe_public(session, f"http://127.0.0.1:{port}/", timeout=TIMEOUT)
            assert (status, final) == (200, f"http://127.0.0.1:{port}/")
        finally:
            await runner.cleanup()

    asyncio.run(scenario())


def test_tls_probe_refuses_private_and_non_https() -> None:
    async def scenario() -> None:
        assert await probe_tls_expiry("https://127.0.0.1/", 1) is None
        assert await probe_tls_expiry("https://localhost/", 1) is None
        assert await probe_tls_expiry("http://example.com/", 1) is None

    asyncio.run(scenario())


def test_public_client_session_is_constructible() -> None:
    async def scenario() -> None:
        session = public_client_session()
        await session.close()

    asyncio.run(scenario())
