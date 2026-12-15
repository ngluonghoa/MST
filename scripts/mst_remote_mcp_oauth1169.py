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
from scripts.mst_remote_mcp_pin1315 import offline_pin
from scripts.mst_remote_mcp_discovery1159 import (
    AuthorizationMetadata, AdvertisedCapabilities, remote_provider, require_provider_url,
)


class OAuthDenied(ValueError):
    """Fixed diagnostic without secret content."""


def callback_uri(uri: str) -> str:
    if type(uri) is not str or not uri.isascii() or len(uri) > 2048:
        raise OAuthDenied("CALLBACK_URI_DENIED")
    if any(ord(c) <= 32 or ord(c) == 127 for c in uri):
        raise OAuthDenied("CALLBACK_URI_DENIED")
    try:
        parts = urlsplit(uri)
        host = parts.hostname or ""
    except ValueError:
        raise OAuthDenied("CALLBACK_URI_DENIED") from None
    labels = host.split(".")
    if (parts.scheme != "https" or parts.netloc != host or len(labels) < 2 or len(host) > 253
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
        if any(type(value) is not str for value in (
                self.provider, self.resource, self.issuer, self.authorization_endpoint,
                self.token_endpoint, self.client_id, self.redirect_uri)):
            raise OAuthDenied("CLIENT_IDENTITY_TYPE_DENIED")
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
    if (type(endpoints) is not AuthorizationMetadata
            or type(capabilities) is not AdvertisedCapabilities
            or any(type(getattr(capabilities, k, None)) is not bool for k in (
                "authorization_code", "pkce_s256", "dynamic_registration",
                "refresh_token", "public_client"))
            or not all(getattr(capabilities, k) is True for k in (
                "authorization_code", "pkce_s256", "public_client"))):
        raise OAuthDenied("PUBLIC_PKCE_CAPABILITY_UNVERIFIED")
    if any(type(getattr(endpoints, k, None)) is not str for k in
           ("issuer", "authorization_endpoint", "token_endpoint")):
        raise OAuthDenied("CLIENT_ENDPOINT_IDENTITY_DENIED")
    p = remote_provider(provider)
    return PublicClient(provider, p.resource, endpoints.issuer,
                        endpoints.authorization_endpoint, endpoints.token_endpoint,
                        client_id, registered_redirect)


_VERIFIER = re.compile(r"[A-Za-z0-9._~-]{43,128}")


def pkce_challenge(verifier: str) -> str:
    if type(verifier) is not str or not _VERIFIER.fullmatch(verifier):
        raise OAuthDenied("PKCE_VERIFIER_DENIED")
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")


def new_pkce_verifier() -> str:
    return secrets.token_urlsafe(32)


_STATE = re.compile(r"[A-Za-z0-9_-]{43}")


def _utc(value: datetime) -> datetime:
    if type(value) is not datetime or value.tzinfo is not timezone.utc:
        raise OAuthDenied("UTC_CLOCK_REQUIRED")
    return value


@dataclass(frozen=True)
class AuthorizationSession:
    client: PublicClient
    created_at: datetime
    expires_at: datetime
    state: str = field(repr=False)
    verifier: str = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.client) is not PublicClient:
            raise OAuthDenied("CLIENT_REQUIRED")
        PublicClient.__post_init__(self.client)
        start,end=_utc(self.created_at),_utc(self.expires_at)
        if not timedelta(seconds=1) <= end-start <= timedelta(minutes=10):
            raise OAuthDenied("SESSION_TTL_DENIED")
        if type(self.state) is not str or not _STATE.fullmatch(self.state):
            raise OAuthDenied("SESSION_STATE_DENIED")
        pkce_challenge(self.verifier)
        if hmac.compare_digest(self.state,self.verifier):
            raise OAuthDenied("SESSION_SECRET_REUSE")


def new_session(client: PublicClient, now: datetime, ttl_seconds: int=300) -> AuthorizationSession:
    if type(ttl_seconds) is not int or not 1 <= ttl_seconds <= 600:
        raise OAuthDenied("SESSION_TTL_DENIED")
    if type(client) is not PublicClient:
        raise OAuthDenied("CLIENT_REQUIRED")
    try:
        PublicClient.__post_init__(client)
    except (ValueError, TypeError, AttributeError):
        raise OAuthDenied("CLIENT_REQUIRED") from None
    start = _utc(now)
    try:
        end = start + timedelta(seconds=ttl_seconds)
    except OverflowError:
        raise OAuthDenied("SESSION_TTL_DENIED") from None
    return AuthorizationSession(client,start,end,
                                secrets.token_urlsafe(32),new_pkce_verifier())


def require_session(session: AuthorizationSession) -> AuthorizationSession:
    try:
        if (type(session) is not AuthorizationSession or type(session.client) is not PublicClient
                or type(session.created_at) is not datetime or type(session.expires_at) is not datetime
                or type(session.state) is not str or type(session.verifier) is not str):
            raise OAuthDenied("SESSION_INVALID")
        PublicClient.__post_init__(session.client)
        AuthorizationSession.__post_init__(session)
    except (ValueError, TypeError, AttributeError):
        raise OAuthDenied("SESSION_INVALID") from None
    return session


def require_live_session(session: AuthorizationSession, now: datetime) -> None:
    require_session(session)
    if type(now) is not datetime or not session.created_at <= _utc(now) < session.expires_at:
        raise OAuthDenied("SESSION_EXPIRED_OR_FUTURE")


def authorization_url(session: AuthorizationSession, now: datetime) -> str:
    """Explicit caller invocation; never opens or logs a URL."""
    require_live_session(session,now)
    c=session.client
    params={
        "response_type":"code", "client_id":c.client_id, "redirect_uri":c.redirect_uri,
        "state":session.state, "code_challenge":pkce_challenge(session.verifier),
        "code_challenge_method":"S256", "resource":c.resource,
    }
    return c.authorization_endpoint+"?"+urlencode(params)


def callback_parameters(session: AuthorizationSession, received_uri: str) -> dict[str,str]:
    require_session(session)
    if type(received_uri) is not str or not received_uri.isascii() or len(received_uri)>8192:
        raise OAuthDenied("CALLBACK_RESPONSE_DENIED")
    if any(ord(c)<=32 or ord(c)==127 for c in received_uri) or "#" in received_uri:
        raise OAuthDenied("CALLBACK_RESPONSE_DENIED")
    origin,sep,query=received_uri.partition("?")
    if origin!=session.client.redirect_uri or not sep or not query:
        raise OAuthDenied("CALLBACK_IDENTITY_MISMATCH")
    if re.search(r"%(?![0-9A-Fa-f]{2})",query):
        raise OAuthDenied("CALLBACK_QUERY_DENIED")
    try:
        pairs=parse_qsl(query,keep_blank_values=True,strict_parsing=True,
                        encoding="utf-8",errors="strict",max_num_fields=8)
    except (ValueError,UnicodeError):
        raise OAuthDenied("CALLBACK_QUERY_DENIED") from None
    result={}
    for k,v in pairs:
        if (k in result or k not in {"state","code","iss","error","error_description","error_uri"}
                or not v or not v.isascii() or any(ord(ch)<32 or ord(ch)==127 for ch in v)):
            raise OAuthDenied("CALLBACK_QUERY_DENIED")
        result[k]=v
    return result


@dataclass(frozen=True)
class CallbackCode:
    session: AuthorizationSession
    code: str = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.code) is not str or not re.fullmatch(r"[!-~]{1,2048}",self.code):
            raise OAuthDenied("CALLBACK_CODE_DENIED")
        require_session(self.session)


def validate_callback(session: AuthorizationSession, received_uri: str, now: datetime,
                      *, require_issuer: bool=True) -> CallbackCode:
    require_live_session(session,now)
    if type(require_issuer) is not bool:
        raise OAuthDenied("ISSUER_POLICY_DENIED")
    p=callback_parameters(session,received_uri)
    if not hmac.compare_digest(p.get("state",""),session.state):
        raise OAuthDenied("CALLBACK_STATE_MISMATCH")
    if ("iss" in p and p["iss"]!=session.client.issuer) or (require_issuer and "iss" not in p):
        raise OAuthDenied("CALLBACK_ISSUER_MISMATCH")
    if "error" in p:
        if "code" in p:
            raise OAuthDenied("CALLBACK_RESULT_AMBIGUOUS")
        raise OAuthDenied("AUTHORIZATION_NOT_GRANTED")
    if "code" not in p or "error_description" in p or "error_uri" in p:
        raise OAuthDenied("CALLBACK_RESULT_DENIED")
    return CallbackCode(session,p["code"])


class CallbackConsumer:
    """Process-local one-shot latch only; not durable distributed replay protection."""
    def __init__(self, session: AuthorizationSession) -> None:
        require_session(session)
        self._session=session
        self._pin: tuple | None = offline_pin(session, (AuthorizationSession, PublicClient))
        self._lock=Lock()
        self._consumed=False

    def consume(self, received_uri: str, now: datetime, *, require_issuer: bool=True) -> CallbackCode:
        with self._lock:
            if self._consumed:
                raise OAuthDenied("CALLBACK_ALREADY_CONSUMED")
            try:
                if self._pin != offline_pin(self._session, (AuthorizationSession, PublicClient)):
                    raise OAuthDenied("CALLBACK_BINDING_DRIFT")
            except (ValueError, TypeError, AttributeError):
                self._consumed = True
                self._pin = None
                self._session = None
                raise OAuthDenied("CALLBACK_BINDING_DRIFT") from None
            result=validate_callback(self._session,received_uri,now,require_issuer=require_issuer)
            self._consumed=True
            self._pin = None
            self._session = None
            return result


@dataclass(frozen=True)
class CodeExchangeIntent:
    endpoint: str
    body: bytes = field(repr=False)
    content_type: str = "application/x-www-form-urlencoded"


def require_callback_code(result: CallbackCode, now: datetime) -> CallbackCode:
    if (type(result) is not CallbackCode or type(getattr(result, "code", None)) is not str
            or type(getattr(result, "session", None)) is not AuthorizationSession):
        raise OAuthDenied("CALLBACK_CODE_REQUIRED")
    CallbackCode.__post_init__(result)
    require_live_session(result.session, now)
    return result


def prepare_code_exchange(result: CallbackCode, now: datetime) -> CodeExchangeIntent:
    """In-memory intent, not a POST or durable single-use exchange."""
    require_callback_code(result, now)
    s=result.session
    c=s.client
    data=urlencode({"grant_type":"authorization_code","code":result.code,
                    "redirect_uri":c.redirect_uri,"client_id":c.client_id,
                    "code_verifier":s.verifier,"resource":c.resource}).encode("ascii")
    if len(data)>8192:
        raise OAuthDenied("EXCHANGE_FORM_TOO_LARGE")
    return CodeExchangeIntent(c.token_endpoint,data)

