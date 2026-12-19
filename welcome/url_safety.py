"""SSRF-resistant helpers for fetching bounded public HTTP resources.

CANONICAL SOURCE. Cogs install independently through Red Downloader, so every cog that uses
this module carries a byte-identical copy at ``<cog>/url_safety.py``. Edit only this file,
then run ``python scripts/sync_shared.py``. ``tests/test_shared_sync.py`` fails if a copy drifts.

Two layers, both required:

* ``validate_public_http_url`` rejects literal private hosts, credentials and odd schemes. aiohttp
  never consults a resolver for IP literals, so this check is the only thing covering them.
* ``public_client_session`` resolves names through ``PublicNetworkResolver``, so the address that
  is actually connected to is the address that was checked. Resolving first and connecting later
  is a DNS-rebinding hole; do not do that.

Redirects are never followed automatically: ``fetch_public_bytes`` and ``probe_public`` re-validate
every hop. ``probe_tls_expiry`` applies the same rule to raw TLS connections.
"""

from __future__ import annotations

import asyncio
import ipaddress
import socket
import ssl
from contextlib import suppress
from urllib.parse import urljoin, urlparse

import aiohttp

_REDIRECT_STATUSES = {301, 302, 303, 307, 308}


class URLSafetyError(ValueError):
    """Raised when a URL is unsafe or a bounded download cannot be completed."""


class RemoteHTTPError(URLSafetyError):
    """Raised when a remote server returns a non-success status."""

    def __init__(self, status: int) -> None:
        self.status = status
        super().__init__(f"The URL returned HTTP {status}.")


def _public_ip(address: str) -> bool:
    try:
        return ipaddress.ip_address(address).is_global
    except ValueError:
        return False


def validate_public_http_url(url: str) -> str:
    """Return a normalized HTTP(S) URL that cannot directly name a private host."""
    try:
        parsed = urlparse(str(url).strip())
        hostname = parsed.hostname
        # Accessing ``port`` also validates malformed and out-of-range values.
        _port = parsed.port
    except (UnicodeError, ValueError) as exc:
        raise URLSafetyError("The provided URL is invalid.") from exc
    if parsed.scheme.lower() not in {"http", "https"}:
        raise URLSafetyError("Only public HTTP(S) links are supported.")
    if not hostname:
        raise URLSafetyError("The URL must include a hostname.")
    if parsed.username is not None or parsed.password is not None:
        raise URLSafetyError("URLs containing credentials are not supported.")

    hostname = hostname.rstrip(".").lower()
    if hostname == "localhost" or hostname.endswith((".localhost", ".local")):
        raise URLSafetyError("Local and private-network URLs are not supported.")

    try:
        literal = ipaddress.ip_address(hostname)
    except ValueError:
        literal = None
    if literal is not None and not literal.is_global:
        raise URLSafetyError("Local and private-network URLs are not supported.")
    return parsed.geturl()


class PublicNetworkResolver(aiohttp.abc.AbstractResolver):
    """Resolve DNS through aiohttp while rejecting every non-global address."""

    def __init__(self) -> None:
        self._resolver = aiohttp.resolver.DefaultResolver()

    async def resolve(
        self,
        host: str,
        port: int = 0,
        family: socket.AddressFamily = socket.AF_INET,
    ) -> list[dict[str, object]]:
        records = await self._resolver.resolve(host, port, family)
        if not records or any(not _public_ip(str(record.get("host", ""))) for record in records):
            raise OSError("The hostname resolves to a local or private-network address.")
        return records

    async def close(self) -> None:
        await self._resolver.close()


def public_client_session() -> aiohttp.ClientSession:
    """Create a session whose actual connection resolver rejects private networks."""
    connector = aiohttp.TCPConnector(
        resolver=PublicNetworkResolver(),
        ttl_dns_cache=0,
    )
    return aiohttp.ClientSession(connector=connector)


async def fetch_public_bytes(
    session: aiohttp.ClientSession,
    url: str,
    *,
    max_bytes: int,
    timeout: aiohttp.ClientTimeout,
    required_content_type_prefix: str | None = None,
    max_redirects: int = 5,
) -> tuple[bytes, str, str]:
    """Fetch a public URL with redirect validation and a streaming byte ceiling."""
    current_url = validate_public_http_url(url)

    for redirect_count in range(max_redirects + 1):
        try:
            async with session.get(
                current_url,
                timeout=timeout,
                allow_redirects=False,
            ) as response:
                if response.status in _REDIRECT_STATUSES:
                    location = response.headers.get("Location")
                    if not location:
                        raise URLSafetyError("The remote server returned an invalid redirect.")
                    if redirect_count >= max_redirects:
                        raise URLSafetyError("The URL redirected too many times.")
                    current_url = validate_public_http_url(urljoin(current_url, location))
                    continue

                if response.status != 200:
                    raise RemoteHTTPError(response.status)

                content_type = response.headers.get("Content-Type", "").split(";", 1)[0].lower()
                if required_content_type_prefix and not content_type.startswith(
                    required_content_type_prefix,
                ):
                    raise URLSafetyError(
                        f"The provided URL did not return {required_content_type_prefix.rstrip('/')} data.",
                    )

                content_length = response.headers.get("Content-Length")
                if content_length:
                    try:
                        declared_size = int(content_length)
                    except ValueError as exc:
                        raise URLSafetyError("The remote server returned an invalid content length.") from exc
                    if declared_size > max_bytes:
                        raise URLSafetyError(
                            f"The remote resource is larger than {max_bytes:,} bytes.",
                        )

                data = bytearray()
                async for chunk in response.content.iter_chunked(64 * 1024):
                    data.extend(chunk)
                    if len(data) > max_bytes:
                        raise URLSafetyError(
                            f"The remote resource is larger than {max_bytes:,} bytes.",
                        )
                return bytes(data), content_type, current_url
        except (aiohttp.InvalidURL, UnicodeError) as exc:
            raise URLSafetyError("The provided URL is invalid.") from exc

    raise URLSafetyError("The URL redirected too many times.")


async def probe_public(
    session: aiohttp.ClientSession,
    url: str,
    *,
    timeout: aiohttp.ClientTimeout,
    max_redirects: int = 8,
) -> tuple[int, str]:
    """Return ``(status, final_url)`` after following redirects, validating every hop.

    The body is never read. Use a session from ``public_client_session`` so the connection
    itself is checked, not only the URL text.
    """
    current_url = validate_public_http_url(url)
    for _hop in range(max_redirects + 1):
        try:
            async with session.get(
                current_url,
                timeout=timeout,
                allow_redirects=False,
                read_until_eof=False,
            ) as response:
                location = response.headers.get("Location")
                if response.status in _REDIRECT_STATUSES and location:
                    current_url = validate_public_http_url(urljoin(current_url, location))
                    continue
                return response.status, current_url
        except (aiohttp.InvalidURL, UnicodeError) as exc:
            raise URLSafetyError("The provided URL is invalid.") from exc
    raise URLSafetyError("The URL redirected too many times.")


async def probe_tls_expiry(url: str, timeout: float) -> int | None:
    """Return the leaf certificate expiry (unix seconds) for an https URL, or ``None``.

    Resolves the host once, requires every address to be global, and connects to that exact
    address, so a hostname cannot be rebound to an internal address between check and use.
    """
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        port = parsed.port or 443
    except ValueError:
        return None
    if parsed.scheme != "https" or not hostname:
        return None
    try:
        validate_public_http_url(url)
        records = await asyncio.get_running_loop().getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    except (URLSafetyError, OSError):
        return None
    if not records or any(not _public_ip(str(record[4][0])) for record in records):
        return None

    writer = None
    try:
        _reader, writer = await asyncio.wait_for(
            asyncio.open_connection(
                str(records[0][4][0]),
                port,
                ssl=ssl.create_default_context(),
                server_hostname=hostname,
            ),
            timeout=timeout,
        )
        ssl_object = writer.get_extra_info("ssl_object")
        certificate = ssl_object.getpeercert() if ssl_object else None
        not_after = certificate.get("notAfter") if certificate else None
        return int(ssl.cert_time_to_seconds(not_after)) if not_after else None
    except (OSError, asyncio.TimeoutError, ssl.SSLError, ValueError):
        return None
    finally:
        if writer:
            writer.close()
            with suppress(OSError, ssl.SSLError):
                await writer.wait_closed()
