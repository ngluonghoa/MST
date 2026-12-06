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

