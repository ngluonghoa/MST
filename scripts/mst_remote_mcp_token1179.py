"""MST Remote MCP token lifecycle candidate; offline validation only.

No HTTP, persistence, source licence grant or token audience attestation.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import hmac
import re
from urllib.parse import urlencode

from scripts.mst_remote_mcp_discovery1159 import decode_metadata, DiscoveryError
from scripts.mst_remote_mcp_oauth1169 import PublicClient, AuthorizationSession, CallbackCode, require_live_session


class TokenDenied(ValueError):
    """Fixed diagnostic without provider payload or token content."""


_SCOPE = re.compile(r"[\x21\x23-\x5b\x5d-\x7e]{1,128}")


def _scope_set(value: object) -> frozenset[str]:
    if not isinstance(value, str) or len(value) > 2048:
        raise TokenDenied("SCOPE_INVALID")
    parts = value.split(" ")
    if not parts or len(parts) > 16 or any(not _SCOPE.fullmatch(x) for x in parts) or len(set(parts)) != len(parts):
        raise TokenDenied("SCOPE_INVALID")
    return frozenset(parts)


@dataclass(frozen=True)
class TokenPolicy:
    """Caller-reviewed exact read scopes; does not prove external approval."""
    client: PublicClient
    requested_scopes: str
    allow_refresh: bool
    max_access_seconds: int = 3600

    def __post_init__(self) -> None:
        if not isinstance(self.client, PublicClient) or type(self.allow_refresh) is not bool:
            raise TokenDenied("POLICY_INVALID")
        _scope_set(self.requested_scopes)
        if type(self.max_access_seconds) is not int or not 1 <= self.max_access_seconds <= 86400:
            raise TokenDenied("POLICY_INVALID")

