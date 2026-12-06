"""Remote MCP OAuth preparation only; no network, credentials or storage."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import base64
import hashlib
import hmac
import re
import secrets
from urllib.parse import parse_qsl, urlencode, urlsplit
from threading import Lock
from scripts.mst_remote_mcp_discovery1159 import (
    AuthorizationMetadata, AdvertisedCapabilities, remote_provider, require_provider_url,
)


class OAuthDenied(ValueError):
    """Fixed diagnostic without secret content."""


def callback_uri(uri: str) -> str:
    if not isinstance(uri, str) or not uri.isascii() or len(uri) > 2048:
        raise OAuthDenied("CALLBACK_URI_DENIED")
    if any(ord(c) <= 32 or ord(c) == 127 for c in uri):
        raise OAuthDenied("CALLBACK_URI_DENIED")
    try:
        parts = urlsplit(uri)
        host = parts.hostname or ""
    except ValueError:
        raise OAuthDenied("CALLBACK_URI_DENIED") from None
    labels = host.split(".")
    if (parts.scheme != "https" or parts.netloc != host or len(labels) < 2
            or not re.fullmatch(r"[a-z][a-z0-9-]*", labels[-1])
            or any(not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", x) for x in labels)
            or "?" in uri or "#" in uri
            or parts.path == "/" or not re.fullmatch(r"/[A-Za-z0-9_./-]+", parts.path)
            or "//" in parts.path or any(x in (".", "..") for x in parts.path.split("/"))):
        raise OAuthDenied("CALLBACK_URI_DENIED")
    return uri


_CLIENT_ID = re.compile(r"[A-Za-z0-9._~-]{1,256}")


@dataclass(frozen=True)
class PublicClient:
    provider: str
    resource: str
    issuer: str
    authorization_endpoint: str
    token_endpoint: str
    client_id: str = field(repr=False)
    redirect_uri: str

    def __post_init__(self) -> None:
        p = remote_provider(self.provider)
        if self.resource != p.resource:
            raise OAuthDenied("CLIENT_RESOURCE_MISMATCH")
        for url in (self.issuer, self.authorization_endpoint, self.token_endpoint):
            require_provider_url(url, p)
        if self.authorization_endpoint == self.token_endpoint:
            raise OAuthDenied("CLIENT_ENDPOINT_COLLISION")
        if not isinstance(self.client_id, str) or not _CLIENT_ID.fullmatch(self.client_id):
            raise OAuthDenied("CLIENT_ID_DENIED")
        callback_uri(self.redirect_uri)


def bind_public_client(provider: str, endpoints: AuthorizationMetadata,
                       capabilities: AdvertisedCapabilities, client_id: str,
                       registered_redirect: str) -> PublicClient:
    """Caller supplies independently verified registration; never registers."""
    if not isinstance(capabilities, AdvertisedCapabilities) or not all(
            getattr(capabilities, k) is True for k in (
                "authorization_code", "pkce_s256", "public_client")):
        raise OAuthDenied("PUBLIC_PKCE_CAPABILITY_UNVERIFIED")
    p = remote_provider(provider)
    return PublicClient(provider, p.resource, endpoints.issuer,
                        endpoints.authorization_endpoint, endpoints.token_endpoint,
                        client_id, registered_redirect)


_VERIFIER = re.compile(r"[A-Za-z0-9._~-]{43,128}")


def pkce_challenge(verifier: str) -> str:
    if not isinstance(verifier,str) or not _VERIFIER.fullmatch(verifier):
        raise OAuthDenied("PKCE_VERIFIER_DENIED")
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")


def new_pkce_verifier() -> str:
    return secrets.token_urlsafe(32)

