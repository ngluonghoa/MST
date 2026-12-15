"""MST Remote MCP token lifecycle candidate; offline validation only.

No HTTP, persistence, source licence grant or token audience attestation.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import hmac
import math
import re
from urllib.parse import urlencode

from scripts.mst_remote_mcp_discovery1159 import decode_metadata, DiscoveryError, bounded_json_wire_size
from scripts.mst_remote_mcp_pin1315 import offline_pin
from scripts.mst_remote_mcp_oauth1169 import PublicClient, AuthorizationSession, CallbackCode, require_live_session, require_callback_code


class TokenDenied(ValueError):
    """Fixed diagnostic without provider payload or token content."""


_SCOPE = re.compile(r"[\x21\x23-\x5b\x5d-\x7e]{1,128}")


def _scope_set(value: object) -> frozenset[str]:
    if type(value) is not str or len(value) > 2048:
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
        if (not {"client", "requested_scopes", "allow_refresh", "max_access_seconds"} <= vars(self).keys()
                or type(self.client) is not PublicClient or type(self.allow_refresh) is not bool):
            raise TokenDenied("POLICY_INVALID")
        try:
            PublicClient.__post_init__(self.client)
        except (ValueError, TypeError, AttributeError):
            raise TokenDenied("POLICY_INVALID") from None
        _scope_set(self.requested_scopes)
        if type(self.max_access_seconds) is not int or not 1 <= self.max_access_seconds <= 86400:
            raise TokenDenied("POLICY_INVALID")


from scripts.mst_remote_mcp_oauth1169 import authorization_url, prepare_code_exchange, CodeExchangeIntent


def require_token_policy(policy: TokenPolicy) -> TokenPolicy:
    try:
        if (type(policy) is not TokenPolicy or type(policy.client) is not PublicClient
                or type(policy.requested_scopes) is not str):
            raise TokenDenied("POLICY_INVALID")
        PublicClient.__post_init__(policy.client)
        TokenPolicy.__post_init__(policy)
    except (ValueError, TypeError, AttributeError):
        raise TokenDenied("POLICY_INVALID") from None
    return policy


def scoped_authorization_url(policy: TokenPolicy, session: AuthorizationSession, now: datetime) -> str:
    require_token_policy(policy)
    require_live_session(session, now)
    if session.client != policy.client:
        raise TokenDenied("CLIENT_BINDING_MISMATCH")
    return authorization_url(session,now)+"&"+urlencode({"scope":policy.requested_scopes})


def scoped_code_exchange(policy: TokenPolicy, result: CallbackCode, now: datetime) -> CodeExchangeIntent:
    require_token_policy(policy)
    require_callback_code(result, now)
    if result.session.client != policy.client:
        raise TokenDenied("CLIENT_BINDING_MISMATCH")
    # RFC6749 authorization_code exchange has no scope parameter.
    return prepare_code_exchange(result,now)


def token_response(body: bytes) -> dict[str, object]:
    try:
        obj=decode_metadata(body)
    except DiscoveryError:
        raise TokenDenied("TOKEN_RESPONSE_INVALID") from None
    _require_token_object(obj)
    if "access_token" not in obj or "token_type" not in obj:
        raise TokenDenied("TOKEN_RESPONSE_INCOMPLETE")
    return obj


_BEARER = re.compile(r"[A-Za-z0-9._~+/-]{1,8192}={0,8}")
_REFRESH = re.compile(r"[!-~]{1,8192}")


def _token_string(value: object, *, bearer: bool) -> str:
    pattern=_BEARER if bearer else _REFRESH
    if type(value) is not str or not pattern.fullmatch(value):
        raise TokenDenied("TOKEN_VALUE_INVALID")
    return value


@dataclass(frozen=True)
class SecretTokens:
    access_token: str = field(repr=False)
    refresh_token: str | None = field(repr=False, default=None)

    def __post_init__(self) -> None:
        if not {"access_token", "refresh_token"} <= vars(self).keys():
            raise TokenDenied("TOKEN_VALUE_INVALID")
        _token_string(self.access_token,bearer=True)
        if self.refresh_token is not None:
            _token_string(self.refresh_token,bearer=False)
            if hmac.compare_digest(self.access_token,self.refresh_token):
                raise TokenDenied("TOKEN_ROLE_COLLISION")


def _require_token_object(obj: dict[str, object]) -> None:
    if type(obj) is not dict or len(obj)>65536:
        raise TokenDenied("TOKEN_RESPONSE_INVALID")
    budget=65536
    try:
        for key in obj:
            if type(key) is not str or len(key)>budget:
                raise TokenDenied("TOKEN_RESPONSE_INVALID")
            budget-=len(key.encode("utf-8"))
            if budget<0:
                raise TokenDenied("TOKEN_RESPONSE_INVALID")
    except UnicodeError:
        raise TokenDenied("TOKEN_RESPONSE_INVALID") from None
    if any(k in obj for k in ("error", "error_description", "error_uri")):
        if any(k in obj for k in ("access_token","refresh_token","token_type")):
            raise TokenDenied("TOKEN_RESPONSE_AMBIGUOUS")
        raise TokenDenied("TOKEN_GRANT_DENIED")
    if any(k in obj for k in ("id_token", "issued_token_type")):
        raise TokenDenied("TOKEN_CREDENTIAL_UNSUPPORTED")
    _require_token_extensions(obj)


def _require_token_extensions(obj: dict[str, object]) -> None:
    # Direct callers may not have passed through the JSON decoder. Unknown
    # extension values remain ignored, but must be bounded JSON values.
    known = {"access_token", "refresh_token", "token_type", "expires_in", "scope"}
    budget = 65536
    text_budget = 65536
    def consume_text(value: str) -> None:
        nonlocal text_budget
        if len(value) > text_budget:
            raise TokenDenied("TOKEN_RESPONSE_INVALID")
        text_budget -= len(value.encode("utf-8"))
        if text_budget < 0:
            raise TokenDenied("TOKEN_RESPONSE_INVALID")
    def check(value: object, depth: int) -> None:
        nonlocal budget, text_budget
        budget -= 1
        if budget < 0 or depth > 64:
            raise TokenDenied("TOKEN_RESPONSE_INVALID")
        if type(value) is dict:
            if len(value) > budget:
                raise TokenDenied("TOKEN_RESPONSE_INVALID")
            for key, child in value.items():
                if type(key) is not str:
                    raise TokenDenied("TOKEN_RESPONSE_INVALID")
                consume_text(key)
                check(child, depth + 1)
        elif type(value) is list:
            if len(value) > budget:
                raise TokenDenied("TOKEN_RESPONSE_INVALID")
            for child in value:
                check(child, depth + 1)
        elif type(value) is str:
            consume_text(value)
        elif type(value) is int:
            text_budget -= max(1, (value.bit_length() * 30103 + 99999) // 100000) + int(value < 0)
            if text_budget < 0:
                raise TokenDenied("TOKEN_RESPONSE_INVALID")
        elif type(value) is float:
            if not math.isfinite(value):
                raise TokenDenied("TOKEN_RESPONSE_INVALID")
        elif value is not None and type(value) is not bool:
            raise TokenDenied("TOKEN_RESPONSE_INVALID")
    try:
        for key, child in obj.items():
            if key not in known:
                consume_text(key)
                check(child, 0)
        bounded_json_wire_size({key: child for key, child in obj.items() if key not in known})
    except (UnicodeError, RecursionError, DiscoveryError):
        raise TokenDenied("TOKEN_RESPONSE_INVALID") from None


def extract_tokens(obj: dict[str,object], policy: TokenPolicy) -> SecretTokens:
    require_token_policy(policy)
    _require_token_object(obj)
    kind=obj.get("token_type")
    if type(kind) is not str or len(kind) != 6 or kind.lower() != "bearer":
        raise TokenDenied("TOKEN_TYPE_DENIED")
    access=_token_string(obj.get("access_token"),bearer=True)
    refresh=None
    if "refresh_token" in obj:
        if not policy.allow_refresh:
            raise TokenDenied("REFRESH_NOT_APPROVED")
        refresh=_token_string(obj["refresh_token"],bearer=False)
    return SecretTokens(access,refresh)


def _utc(value: datetime) -> datetime:
    if type(value) is not datetime or value.tzinfo is not timezone.utc:
        raise TokenDenied("TOKEN_CLOCK_DENIED")
    return value


def validated_expiry(obj: dict[str,object], policy: TokenPolicy, received: datetime) -> datetime:
    require_token_policy(policy)
    _require_token_object(obj)
    seconds=obj.get("expires_in")
    if type(seconds) is not int or not 1 <= seconds <= policy.max_access_seconds:
        raise TokenDenied("TOKEN_EXPIRY_DENIED")
    try:
        return _utc(received)+timedelta(seconds=seconds)
    except OverflowError:
        raise TokenDenied("TOKEN_EXPIRY_DENIED") from None


def validated_scopes(obj: dict[str,object], policy: TokenPolicy) -> frozenset[str]:
    require_token_policy(policy)
    _require_token_object(obj)
    # Conservative first qualification requires explicit echo, not inferred scope.
    granted=_scope_set(obj.get("scope"))
    if granted != _scope_set(policy.requested_scopes):
        raise TokenDenied("TOKEN_SCOPE_MISMATCH")
    return granted


@dataclass(frozen=True)
class TokenLease:
    policy: TokenPolicy
    received_at: datetime
    expires_at: datetime
    scopes: frozenset[str]
    generation: int
    secrets: SecretTokens = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.policy) is not TokenPolicy or type(self.secrets) is not SecretTokens:
            raise TokenDenied("LEASE_INVALID")
        require_token_policy(self.policy)
        SecretTokens.__post_init__(self.secrets)
        if not timedelta(seconds=1) <= _utc(self.expires_at)-_utc(self.received_at) <= timedelta(seconds=self.policy.max_access_seconds):
            raise TokenDenied("LEASE_LIFETIME_DENIED")
        if (type(self.scopes) is not frozenset or not 1 <= len(self.scopes) <= 16
                or any(type(v) is not str for v in self.scopes)
                or self.scopes != _scope_set(self.policy.requested_scopes)):
            raise TokenDenied("TOKEN_SCOPE_MISMATCH")
        if type(self.generation) is not int or not 0 <= self.generation <= 2**63 - 1:
            raise TokenDenied("LEASE_GENERATION_DENIED")
        if self.secrets.refresh_token is not None and not self.policy.allow_refresh:
            raise TokenDenied("REFRESH_NOT_APPROVED")


def initial_lease(policy: TokenPolicy, result: CallbackCode, body: bytes,
                  received: datetime) -> TokenLease:
    """Parse caller-supplied bytes, not proof of trusted endpoint response."""
    require_token_policy(policy)
    try:
        require_callback_code(result, received)
    except ValueError:
        raise TokenDenied("CALLBACK_CODE_REQUIRED") from None
    if result.session.client != policy.client:
        raise TokenDenied("CLIENT_BINDING_MISMATCH")
    require_live_session(result.session,received)
    obj=token_response(body)
    return TokenLease(policy,received,validated_expiry(obj,policy,received),
                      validated_scopes(obj,policy),0,extract_tokens(obj,policy))


def require_token_lease(lease: TokenLease) -> TokenLease:
    """Revalidate the complete caller-owned lease before any wire construction."""
    try:
        if (type(lease) is not TokenLease or type(lease.policy) is not TokenPolicy
                or type(lease.policy.client) is not PublicClient or type(lease.secrets) is not SecretTokens
                or type(lease.scopes) is not frozenset or not 1 <= len(lease.scopes) <= 16
                or any(type(v) is not str for v in lease.scopes)
                or type(lease.received_at) is not datetime or type(lease.expires_at) is not datetime):
            raise TokenDenied("LEASE_INVALID")
        PublicClient.__post_init__(lease.policy.client)
        TokenPolicy.__post_init__(lease.policy)
        SecretTokens.__post_init__(lease.secrets)
        TokenLease.__post_init__(lease)
        if type(lease.secrets.access_token) is not str or (lease.secrets.refresh_token is not None
                and type(lease.secrets.refresh_token) is not str):
            raise TokenDenied("LEASE_INVALID")
    except (ValueError, TypeError, AttributeError):
        raise TokenDenied("LEASE_INVALID") from None
    return lease


def bearer_value(lease: TokenLease, client: PublicClient, target: str,
                 now: datetime, *, safety_seconds: int=5) -> str:
    """Header value only; caller must not log, redirect or forward it."""
    require_token_lease(lease)
    if type(client) is not PublicClient or type(target) is not str:
        raise TokenDenied("BEARER_TARGET_DENIED")
    try:
        PublicClient.__post_init__(client)
    except (ValueError, TypeError, AttributeError):
        raise TokenDenied("BEARER_TARGET_DENIED") from None
    if client != lease.policy.client or target != client.resource:
        raise TokenDenied("BEARER_TARGET_DENIED")
    if type(safety_seconds) is not int or not 0 <= safety_seconds <= 60:
        raise TokenDenied("LEASE_MARGIN_DENIED")
    t=_utc(now)
    if (not lease.received_at <= t < lease.expires_at
            or lease.expires_at-t <= timedelta(seconds=safety_seconds)):
        raise TokenDenied("LEASE_UNUSABLE")
    return "Bearer "+lease.secrets.access_token


@dataclass(frozen=True)
class RefreshIntent:
    endpoint: str
    generation: int
    body: bytes = field(repr=False)


def prepare_refresh(lease: TokenLease, now: datetime) -> RefreshIntent:
    """No transport; does not assert the server supports refresh or consent."""
    require_token_lease(lease)
    if _utc(now) < lease.received_at:
        raise TokenDenied("TOKEN_CLOCK_DENIED")
    if not lease.policy.allow_refresh or lease.secrets.refresh_token is None:
        raise TokenDenied("REFRESH_UNAVAILABLE")
    if lease.generation == 2**63 - 1:
        raise TokenDenied("LEASE_GENERATION_DENIED")
    c=lease.policy.client
    body=urlencode({"grant_type":"refresh_token","refresh_token":lease.secrets.refresh_token,
                    "client_id":c.client_id,"resource":c.resource,
                    "scope":lease.policy.requested_scopes}).encode("ascii")
    if len(body)>32768:
        raise TokenDenied("REFRESH_FORM_TOO_LARGE")
    return RefreshIntent(c.token_endpoint,lease.generation,body)


def rotated_lease(old: TokenLease, intent: RefreshIntent, body: bytes,
                  received: datetime) -> TokenLease:
    if (type(intent) is not RefreshIntent or type(getattr(intent, "endpoint", None)) is not str
            or type(getattr(intent, "generation", None)) is not int
            or type(getattr(intent, "body", None)) is not bytes
            or intent != prepare_refresh(old,received)):
        raise TokenDenied("REFRESH_INTENT_MISMATCH")
    obj=token_response(body)
    new_secrets=extract_tokens(obj,old.policy)
    if (new_secrets.refresh_token is None or old.secrets.refresh_token is None
            or hmac.compare_digest(new_secrets.refresh_token,old.secrets.refresh_token)
            or hmac.compare_digest(new_secrets.access_token,old.secrets.refresh_token)
            or hmac.compare_digest(new_secrets.refresh_token,old.secrets.access_token)):
        raise TokenDenied("REFRESH_ROTATION_UNVERIFIED")
    return TokenLease(old.policy,received,validated_expiry(obj,old.policy,received),
                      validated_scopes(obj,old.policy),old.generation+1,new_secrets)


from threading import Lock


class InMemoryRefreshGuard:
    """One in-flight refresh per instance; never persist or retry ambiguity.

    Not a durable CAS, distributed lock, secret vault or live transport.
    """
    def __init__(self, lease: TokenLease) -> None:
        require_token_lease(lease)
        self._lock=Lock()
        self._lease: TokenLease | None = lease
        self._lease_pin: tuple | None = self._snapshot(lease)
        self._pending: RefreshIntent | None=None
        self._intent_pin: tuple | None = None
        self._held=False
        self._last_now: datetime | None = lease.received_at

    @staticmethod
    def _snapshot(value: TokenLease | RefreshIntent) -> tuple:
        return offline_pin(value, (TokenLease, TokenPolicy, PublicClient, SecretTokens, RefreshIntent))

    def _hold(self) -> None:
        self._held = True
        self._lease = None
        self._lease_pin = None
        self._pending = None
        self._intent_pin = None
        self._last_now = None

    def _clock(self, now: datetime) -> None:
        if (self._last_now is None or type(now) is not datetime
                or now.tzinfo is not timezone.utc or now < self._last_now):
            self._hold()
            raise TokenDenied("REFRESH_CLOCK_ROLLBACK")
        self._last_now = now

    def _checked_lease(self) -> TokenLease:
        try:
            if self._lease is None or self._lease_pin != self._snapshot(self._lease):
                raise TokenDenied("REFRESH_BINDING_DRIFT")
            return self._lease
        except (ValueError, TypeError, AttributeError):
            self._hold()
            raise TokenDenied("REFRESH_BINDING_DRIFT") from None

    def begin(self, now: datetime) -> RefreshIntent:
        with self._lock:
            if self._held or self._pending is not None:
                raise TokenDenied("REFRESH_GUARD_HOLD")
            lease = self._checked_lease()
            self._clock(now)
            try:
                pending=prepare_refresh(lease,now)
                pin=self._snapshot(pending)
            except BaseException:
                self._hold()
                raise
            self._pending=pending
            self._intent_pin=pin
            return pending

    def complete(self, intent: RefreshIntent, body: bytes, now: datetime) -> TokenLease:
        with self._lock:
            if self._held or self._pending is None or intent is not self._pending:
                raise TokenDenied("REFRESH_GUARD_HOLD")
            try:
                lease = self._checked_lease()
                self._clock(now)
                if self._intent_pin != self._snapshot(intent):
                    raise TokenDenied("REFRESH_BINDING_DRIFT")
                new = rotated_lease(lease,intent,body,now)
                self._lease = new
                self._lease_pin = self._snapshot(new)
            except BaseException:
                self._hold()
                raise
            self._pending=None
            self._intent_pin = None
            return new

    def abandon_ambiguous(self, intent: RefreshIntent) -> None:
        with self._lock:
            if self._pending is None or intent is not self._pending:
                raise TokenDenied("REFRESH_GUARD_HOLD")
            self._hold()
