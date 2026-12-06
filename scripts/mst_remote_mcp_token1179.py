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


from scripts.mst_remote_mcp_oauth1169 import authorization_url, prepare_code_exchange, CodeExchangeIntent


def scoped_authorization_url(policy: TokenPolicy, session: AuthorizationSession, now: datetime) -> str:
    if session.client != policy.client:
        raise TokenDenied("CLIENT_BINDING_MISMATCH")
    return authorization_url(session,now)+"&"+urlencode({"scope":policy.requested_scopes})


def scoped_code_exchange(policy: TokenPolicy, result: CallbackCode, now: datetime) -> CodeExchangeIntent:
    if result.session.client != policy.client:
        raise TokenDenied("CLIENT_BINDING_MISMATCH")
    # RFC6749 authorization_code exchange has no scope parameter.
    return prepare_code_exchange(result,now)


def token_response(body: bytes) -> dict[str, object]:
    try:
        obj=decode_metadata(body)
    except DiscoveryError:
        raise TokenDenied("TOKEN_RESPONSE_INVALID") from None
    if "error" in obj:
        if any(k in obj for k in ("access_token","refresh_token","token_type")):
            raise TokenDenied("TOKEN_RESPONSE_AMBIGUOUS")
        raise TokenDenied("TOKEN_GRANT_DENIED")
    if "access_token" not in obj or "token_type" not in obj:
        raise TokenDenied("TOKEN_RESPONSE_INCOMPLETE")
    return obj

