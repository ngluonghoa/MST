"""MST Cloud MCP discovery only; no credentials, tool calls, or data storage."""
from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlsplit
import json


class DiscoveryError(ValueError):
    """Fixed, non-sensitive failure code."""


@dataclass(frozen=True)
class RemoteProvider:
    name: str
    resource: str
    host: str


_PROVIDERS = {
    "SSI": RemoteProvider("SSI", "https://mcp.ssi.com.vn/mcp", "mcp.ssi.com.vn"),
    "VCBS": RemoteProvider("VCBS", "https://ai.vcbs.com.vn/api/mcp", "ai.vcbs.com.vn"),
}


def remote_provider(name: str) -> RemoteProvider:
    """DNSE remains unqualified until an official remote URL is verified."""
    if name not in _PROVIDERS:
        raise DiscoveryError("PROVIDER_ENDPOINT_UNVERIFIED")
    return _PROVIDERS[name]


def require_provider_url(value: str, provider: RemoteProvider) -> str:
    """Conservative same-host policy; cross-host issuers require a reviewed pin."""
    if not isinstance(value, str) or not value.isascii() or len(value) > 2048:
        raise DiscoveryError("URL_DENIED")
    if any(ord(ch) <= 32 or ord(ch) == 127 for ch in value):
        raise DiscoveryError("URL_DENIED")
    try:
        parts = urlsplit(value)
    except ValueError:
        raise DiscoveryError("URL_DENIED") from None
    if (parts.scheme != "https" or parts.netloc != provider.host
            or parts.query or parts.fragment or "?" in value or "#" in value
            or any(ch in parts.path for ch in ("%", "\\", "//"))
            or any(seg in (".", "..") for seg in parts.path.split("/"))):
        raise DiscoveryError("URL_DENIED")
    return value


def resource_metadata_urls(provider: RemoteProvider) -> tuple[str, ...]:
    """Try path-specific metadata before the root fallback."""
    endpoint = urlsplit(require_provider_url(provider.resource, provider))
    prefix = f"https://{provider.host}/.well-known/oauth-protected-resource"
    return (prefix + endpoint.path, prefix)

