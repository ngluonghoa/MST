"""Observed public metadata qualification, offline only; no transport or authority."""
from __future__ import annotations
from dataclasses import dataclass, field
from scripts.mst_remote_mcp_pin1315 import offline_pin
from datetime import datetime, timezone
from hashlib import sha256
from threading import Lock
from scripts.mst_remote_mcp_discovery1159 import (
    AdvertisedCapabilities, AuthorizationMetadata, DiscoveryError, decode_metadata,
    discovery_provider, resource_issuer, authorization_metadata, advertised_capabilities,
)
from scripts.mst_remote_mcp_evidence1239 import (
    EvidenceDenied, SelectedMetadata, canonical_bytes, verify_bundle, public_projection,
)

class ObservedDenied(ValueError):
    """Fixed diagnostic; no remote content or secrets."""

RUN = 48048536198
JOB = 147415924611
ARTIFACT = 16161574611
CHECKOUT = "88f1dab27b96eed74f2e32ffe3abf0368ea970bc"
ZIP_SHA256 = "9f31c51f58523e52e390537413ffe938c5cf891321b22f5714412210a9b0f197"
BODY_SHA256 = "2e668c95fba17798897653ae7f7a854c1b24f8ff5f016a08491fb3cb7cb5394e"

@dataclass(frozen=True)
class ObservedBundle:
    run: int
    job: int
    artifact: int
    checkout: str
    body: bytes = field(repr=False)

def observed_bundle(run: int, job: int, artifact: int, checkout: str,
                    body: bytes) -> ObservedBundle:
    """Match the independently inspected public projection bytes; not live attestation."""
    if (any(type(x) is not int for x in (run, job, artifact))
            or type(checkout) is not str or type(body) is not bytes
            or not 0 < len(body) <= 65536
            or (run, job, artifact, checkout) != (RUN, JOB, ARTIFACT, CHECKOUT)
            or sha256(body).hexdigest() != BODY_SHA256):
        raise ObservedDenied("OBSERVED_IDENTITY_DENIED")
    try:
        verify_bundle(body, run, 1, checkout)
    except (EvidenceDenied, DiscoveryError):
        raise ObservedDenied("OBSERVED_BUNDLE_DENIED") from None
    return ObservedBundle(run, job, artifact, checkout, body)

def require_bundle(bundle: ObservedBundle) -> ObservedBundle:
    if type(bundle) is not ObservedBundle:
        raise ObservedDenied("OBSERVED_BUNDLE_DENIED")
    try:
        return observed_bundle(bundle.run, bundle.job, bundle.artifact, bundle.checkout, bundle.body)
    except AttributeError:
        raise ObservedDenied("OBSERVED_BUNDLE_DENIED") from None

@dataclass(frozen=True)
class ObservedProvider:
    bundle: ObservedBundle = field(repr=False)
    provider: str
    resource_url: str
    authorization_url: str
    endpoints: AuthorizationMetadata
    capabilities: AdvertisedCapabilities
    projection_sha256: str

def observed_provider(bundle: ObservedBundle, name: str) -> ObservedProvider:
    checked = require_bundle(bundle)
    if type(name) is not str or name not in ("DNSE", "VCBS"):
        raise ObservedDenied("OBSERVED_PROVIDER_HOLD")
    rows = verify_bundle(checked.body, RUN, 1, CHECKOUT)
    p = rows[1 if name == "DNSE" else 2]
    if p.get("provider") != name or p.get("status") != "PUBLIC_METADATA_ONLY":
        raise ObservedDenied("OBSERVED_PROVIDER_HOLD")
    provider = discovery_provider(name)
    issuer = resource_issuer(p["resource"], provider)
    endpoints = authorization_metadata(p["authorization"], issuer, provider)
    caps = advertised_capabilities(p["authorization"], endpoints)
    return ObservedProvider(checked, name, p["resource_url"], p["authorization_url"],
                            endpoints, caps, sha256(canonical_bytes(p)).hexdigest())

def require_provider(observed: ObservedProvider) -> ObservedProvider:
    if (type(observed) is not ObservedProvider
            or not {"bundle", "provider", "resource_url", "authorization_url", "endpoints",
                    "capabilities", "projection_sha256"} <= vars(observed).keys()):
        raise ObservedDenied("OBSERVED_PROVIDER_DENIED")
    try:
        expected = observed_provider(observed.bundle, observed.provider)
        if auth_snapshot(observed) != auth_snapshot(expected):
            raise ObservedDenied("OBSERVED_PROVIDER_DENIED")
    except (ValueError, TypeError, AttributeError):
        raise ObservedDenied("OBSERVED_PROVIDER_DENIED") from None
    return observed

@dataclass(frozen=True)
class QualifiedMetadata:
    observed: ObservedProvider
    resource: bytes = field(repr=False)
    authorization: bytes = field(repr=False)

def qualify_observed(observed: ObservedProvider, resource_url: str, resource: bytes,
                     authorization_url: str, authorization: bytes) -> QualifiedMetadata:
    """Compare caller bytes only; no claim of fresh HTTP provenance."""
    o = require_provider(observed)
    if (type(resource_url) is not str or type(authorization_url) is not str
            or type(resource) is not bytes or type(authorization) is not bytes
            or (resource_url, authorization_url) != (o.resource_url, o.authorization_url)):
        raise ObservedDenied("OBSERVED_SOURCE_DRIFT")
    try:
        p = public_projection(o.provider, SelectedMetadata(resource_url, decode_metadata(resource)),
                              SelectedMetadata(authorization_url, decode_metadata(authorization)))
    except (EvidenceDenied, DiscoveryError):
        raise ObservedDenied("OBSERVED_METADATA_DENIED") from None
    if sha256(canonical_bytes(p)).hexdigest() != o.projection_sha256:
        raise ObservedDenied("OBSERVED_PROJECTION_DRIFT")
    return QualifiedMetadata(o, resource, authorization)

def require_qualified(q: QualifiedMetadata) -> QualifiedMetadata:
    if (type(q) is not QualifiedMetadata
            or not {"observed", "resource", "authorization"} <= vars(q).keys()):
        raise ObservedDenied("OBSERVED_QUALIFICATION_DENIED")
    try:
        o = require_provider(q.observed)
        return qualify_observed(o, o.resource_url, q.resource, o.authorization_url, q.authorization)
    except (TypeError, AttributeError):
        raise ObservedDenied("OBSERVED_QUALIFICATION_DENIED") from None

from scripts.mst_remote_mcp_dcr1199 import (
    RegistrationPolicy, RedirectBinding, RegistrationIntent, RegistrationGuard,
    prepare_registration, require_registration_binding,
)
from scripts.mst_remote_mcp_oauth1169 import PublicClient

def observed_registration(q: QualifiedMetadata, redirect_uri: str, *,
                          allow_refresh: bool = False) -> RedirectBinding:
    o = require_qualified(q).observed
    if (type(allow_refresh) is not bool or
            (allow_refresh and (o.provider != "DNSE" or not o.capabilities.refresh_token))):
        raise ObservedDenied("OBSERVED_REFRESH_DENIED")
    return RedirectBinding(RegistrationPolicy(o.provider, o.endpoints, o.capabilities,
                                              allow_refresh), redirect_uri)

@dataclass(frozen=True)
class ObservedClient:
    qualification: QualifiedMetadata
    intent: RegistrationIntent = field(repr=False)
    client: PublicClient = field(repr=False)

def require_client(c: ObservedClient) -> ObservedClient:
    if (type(c) is not ObservedClient
            or not {"qualification", "intent", "client"} <= vars(c).keys()
            or type(c.intent) is not RegistrationIntent
            or type(c.client) is not PublicClient):
        raise ObservedDenied("OBSERVED_CLIENT_DENIED")
    try:
        PublicClient.__post_init__(c.client)
        require_registration_binding(c.intent.binding)
    except (ValueError, TypeError, AttributeError):
        raise ObservedDenied("OBSERVED_CLIENT_DENIED") from None
    q = require_qualified(c.qualification)
    b = observed_registration(q, c.intent.binding.redirect_uri,
                              allow_refresh=c.intent.binding.policy.allow_refresh)
    o = q.observed
    if (auth_snapshot(c.intent) != auth_snapshot(prepare_registration(b))
            or (c.client.provider, c.client.resource, c.client.issuer,
                c.client.authorization_endpoint, c.client.token_endpoint, c.client.redirect_uri) !=
               (o.provider, discovery_provider(o.provider).resource, o.endpoints.issuer,
                o.endpoints.authorization_endpoint, o.endpoints.token_endpoint, b.redirect_uri)):
        raise ObservedDenied("OBSERVED_CLIENT_DENIED")
    return c

class ObservedRegistrationGuard:
    """One-use offline response parser; caller bytes do not attest registration."""
    def __init__(self, q: QualifiedMetadata, redirect_uri: str, *, allow_refresh: bool = False):
        self._q = require_qualified(q)
        self._qualification_pin = auth_snapshot(self._q)
        self._guard = RegistrationGuard(observed_registration(q, redirect_uri, allow_refresh=allow_refresh))
        self._lock = Lock()
        self._pending: RegistrationIntent | None = None
        self._intent_pin: object = None

    def _drop_registration(self) -> None:
        self._q = None
        self._qualification_pin = None
        self._guard = None
        self._pending = None
        self._intent_pin = None

    def begin(self) -> RegistrationIntent:
        with self._lock:
            if self._guard is None:
                raise ObservedDenied("OBSERVED_REGISTRATION_HOLD")
            if self._qualification_pin != auth_snapshot(require_qualified(self._q)):
                raise ObservedDenied("OBSERVED_QUALIFICATION_DRIFT")
            intent = self._guard.begin()
            self._intent_pin = auth_snapshot(intent)
            self._pending = intent
            return intent

    def complete(self, intent: RegistrationIntent, status: int, media: str, body: bytes) -> ObservedClient:
        with self._lock:
            if self._pending is None or intent is not self._pending:
                raise ObservedDenied("OBSERVED_REGISTRATION_HOLD")
            self._pending = None
            try:
                try:
                    if (self._intent_pin != auth_snapshot(intent)
                            or self._qualification_pin != auth_snapshot(require_qualified(self._q))):
                        raise ObservedDenied("OBSERVED_REGISTRATION_DRIFT")
                except (ValueError, TypeError, AttributeError):
                    self._guard.abandon_ambiguous(intent)
                    raise ObservedDenied("OBSERVED_REGISTRATION_DRIFT") from None
                c = self._guard.complete(intent, status, media, body)
                return require_client(ObservedClient(self._q, intent, c))
            finally:
                self._drop_registration()

    def abandon_ambiguous(self, intent: RegistrationIntent) -> None:
        with self._lock:
            if self._pending is None or intent is not self._pending:
                raise ObservedDenied("OBSERVED_REGISTRATION_HOLD")
            try:
                self._guard.abandon_ambiguous(intent)
            finally:
                self._drop_registration()

from scripts.mst_remote_mcp_token1179 import (
    TokenPolicy, TokenLease, SecretTokens, scoped_authorization_url, scoped_code_exchange,
    initial_lease, InMemoryRefreshGuard, RefreshIntent,
    require_token_policy as require_standalone_token_policy, require_token_lease,
)
from scripts.mst_remote_mcp_oauth1169 import (
    AuthorizationSession, CallbackConsumer, CallbackCode, CodeExchangeIntent, new_session,
)

@dataclass(frozen=True)
class ObservedTokenPolicy:
    registered: ObservedClient
    policy: TokenPolicy = field(repr=False)

def observed_token_policy(c: ObservedClient, requested_scopes: str, *,
                          max_access_seconds: int = 3600) -> ObservedTokenPolicy:
    c = require_client(c)
    return ObservedTokenPolicy(c, TokenPolicy(c.client, requested_scopes,
                               c.intent.binding.policy.allow_refresh, max_access_seconds))

def require_token_policy(p: ObservedTokenPolicy) -> ObservedTokenPolicy:
    if (type(p) is not ObservedTokenPolicy
            or not {"registered", "policy"} <= vars(p).keys()
            or type(p.policy) is not TokenPolicy):
        raise ObservedDenied("OBSERVED_TOKEN_POLICY_DENIED")
    try:
        require_standalone_token_policy(p.policy)
        expected = observed_token_policy(p.registered, p.policy.requested_scopes,
                                         max_access_seconds=p.policy.max_access_seconds)
        if auth_snapshot(p) != auth_snapshot(expected):
            raise ObservedDenied("OBSERVED_TOKEN_POLICY_DENIED")
    except (ValueError, TypeError, AttributeError):
        raise ObservedDenied("OBSERVED_TOKEN_POLICY_DENIED") from None
    return p

@dataclass(frozen=True)
class ObservedAuthorization:
    policy: ObservedTokenPolicy
    session: AuthorizationSession = field(repr=False)
    url: str = field(repr=False)

def observed_authorization(p: ObservedTokenPolicy, now: datetime, *,
                           ttl_seconds: int = 300) -> ObservedAuthorization:
    p = require_token_policy(p)
    s = new_session(p.policy.client, now, ttl_seconds)
    return ObservedAuthorization(p, s, scoped_authorization_url(p.policy, s, now))

def require_authorization(a: ObservedAuthorization, now: datetime) -> None:
    if (type(a) is not ObservedAuthorization
            or not {"policy", "session", "url"} <= vars(a).keys()
            or type(a.url) is not str
            or type(a.session) is not AuthorizationSession):
        raise ObservedDenied("OBSERVED_AUTHORIZATION_DENIED")
    try:
        p = require_token_policy(a.policy)
        if a.url != scoped_authorization_url(p.policy, a.session, now):
            raise ObservedDenied("OBSERVED_AUTHORIZATION_DENIED")
    except (ValueError, TypeError, AttributeError):
        raise ObservedDenied("OBSERVED_AUTHORIZATION_DENIED") from None

@dataclass(frozen=True)
class ObservedLease:
    policy: ObservedTokenPolicy
    lease: TokenLease = field(repr=False)

def require_observed_lease(value: ObservedLease) -> ObservedLease:
    if (type(value) is not ObservedLease
            or not {"policy", "lease"} <= vars(value).keys()
            or type(value.lease) is not TokenLease):
        raise ObservedDenied("OBSERVED_LEASE_DENIED")
    try:
        p = require_token_policy(value.policy)
        require_token_lease(value.lease)
        if auth_snapshot(value.lease.policy) != auth_snapshot(p.policy):
            raise ObservedDenied("OBSERVED_LEASE_DENIED")
    except (ValueError, TypeError, AttributeError):
        raise ObservedDenied("OBSERVED_LEASE_DENIED") from None
    return value

@dataclass(frozen=True)
class ObservedPendingCode:
    callback: CallbackCode = field(repr=False)
    exchange: CodeExchangeIntent = field(repr=False)

class ObservedCodeGuard:
    """Offline one-use latch; no dispatch and no response transport attestation."""
    def __init__(self, a: ObservedAuthorization, now: datetime):
        require_authorization(a, now)
        self._a: ObservedAuthorization | None = a
        self._authorization_pin = auth_snapshot(a)
        self._last_now: datetime | None = now
        self._consumer: CallbackConsumer | None = CallbackConsumer(a.session)
        self._pending: ObservedPendingCode | None = None
        self._exchange_pin: object = None
        self._closed = False
        self._lock = Lock()

    def _drop(self) -> None:
        self._closed = True
        self._pending = None
        self._exchange_pin = None
        self._authorization_pin = None
        self._a = None
        self._consumer = None
        self._last_now = None

    def _check_authorization(self, now: datetime) -> None:
        try:
            if (self._a is None or self._last_now is None or type(now) is not datetime
                    or now.tzinfo is not timezone.utc or now < self._last_now):
                raise ObservedDenied("OBSERVED_CODE_CLOCK_ROLLBACK")
            require_authorization(self._a, now)
            if self._authorization_pin != auth_snapshot(self._a):
                raise ObservedDenied("OBSERVED_AUTHORIZATION_DRIFT")
            self._last_now = now
        except (ValueError, TypeError, AttributeError):
            self._drop()
            raise ObservedDenied("OBSERVED_AUTHORIZATION_DRIFT") from None

    def begin(self, callback: str, now: datetime) -> ObservedPendingCode:
        with self._lock:
            if self._closed or self._pending is not None:
                raise ObservedDenied("OBSERVED_CODE_HOLD")
            self._check_authorization(now)
            if self._consumer is None or self._a is None:
                raise ObservedDenied("OBSERVED_CODE_HOLD")
            c = self._consumer.consume(callback, now, require_issuer=True)
            try:
                self._pending = ObservedPendingCode(c, scoped_code_exchange(self._a.policy.policy, c, now))
                self._exchange_pin = auth_snapshot(self._pending)
                return self._pending
            except (ValueError, TypeError, AttributeError):
                self._drop()
                raise ObservedDenied("OBSERVED_EXCHANGE_DENIED") from None

    def complete(self, pending: ObservedPendingCode, body: bytes, now: datetime) -> ObservedLease:
        with self._lock:
            if self._closed or self._pending is None or pending is not self._pending:
                raise ObservedDenied("OBSERVED_CODE_HOLD")
            self._closed = True
            self._pending = None
            pin, self._exchange_pin = self._exchange_pin, None
            try:
                self._check_authorization(now)
                if self._a is None:
                    raise ObservedDenied("OBSERVED_CODE_HOLD")
                p = self._a.policy
                if (pin != auth_snapshot(pending)
                        or pending.exchange != scoped_code_exchange(p.policy, pending.callback, now)):
                    raise ObservedDenied("OBSERVED_EXCHANGE_DENIED")
                return require_observed_lease(ObservedLease(p, initial_lease(p.policy, pending.callback, body, now)))
            finally:
                self._drop()

    def abandon_ambiguous(self, pending: ObservedPendingCode) -> None:
        with self._lock:
            if self._closed or self._pending is None or pending is not self._pending:
                raise ObservedDenied("OBSERVED_CODE_HOLD")
            self._drop()

class ObservedRefreshGuard:
    """Preserve observed provider binding across one-use offline rotation."""
    def __init__(self, value: ObservedLease):
        value = require_observed_lease(value)
        p = value.policy
        o = p.registered.qualification.observed
        if (o.provider != "DNSE" or not o.capabilities.refresh_token
                or not p.policy.allow_refresh or value.lease.secrets.refresh_token is None):
            raise ObservedDenied("OBSERVED_REFRESH_DENIED")
        self._value: ObservedLease | None = value
        self._lease_pin = auth_snapshot(value)
        self._last_now: datetime | None = value.lease.received_at
        self._guard: InMemoryRefreshGuard | None = InMemoryRefreshGuard(value.lease)
        self._pending: RefreshIntent | None = None
        self._intent_pin: object = None
        self._lock = Lock()

    def _drop(self) -> None:
        self._guard = None
        self._value = None
        self._lease_pin = None
        self._pending = None
        self._intent_pin = None
        self._last_now = None

    def _clock(self, now: datetime) -> None:
        if (self._last_now is None or type(now) is not datetime
                or now.tzinfo is not timezone.utc or now < self._last_now):
            self._drop()
            raise ObservedDenied("OBSERVED_REFRESH_CLOCK_ROLLBACK")
        self._last_now = now

    def _check_lease(self) -> ObservedLease:
        if self._value is None or self._guard is None:
            raise ObservedDenied("OBSERVED_REFRESH_HOLD")
        try:
            value = require_observed_lease(self._value)
            if self._lease_pin != auth_snapshot(value):
                raise ObservedDenied("OBSERVED_REFRESH_LEASE_DRIFT")
            return value
        except (ValueError, TypeError, AttributeError):
            self._drop()
            raise ObservedDenied("OBSERVED_REFRESH_LEASE_DRIFT") from None

    def begin(self, now: datetime) -> RefreshIntent:
        with self._lock:
            if self._pending is not None:
                raise ObservedDenied("OBSERVED_REFRESH_HOLD")
            self._check_lease()
            self._clock(now)
            if self._guard is None:
                raise ObservedDenied("OBSERVED_REFRESH_HOLD")
            try:
                self._pending = self._guard.begin(now)
                self._intent_pin = auth_snapshot(self._pending)
                return self._pending
            except (ValueError, TypeError, AttributeError):
                self._drop()
                raise

    def complete(self, intent: RefreshIntent, body: bytes, now: datetime) -> ObservedLease:
        with self._lock:
            if self._pending is None or intent is not self._pending:
                raise ObservedDenied("OBSERVED_REFRESH_HOLD")
            try:
                value = self._check_lease()
                self._clock(now)
                if self._guard is None:
                    raise ObservedDenied("OBSERVED_REFRESH_HOLD")
                if self._intent_pin != auth_snapshot(intent):
                    raise ObservedDenied("OBSERVED_REFRESH_INTENT_DRIFT")
                new = require_observed_lease(ObservedLease(value.policy, self._guard.complete(intent, body, now)))
                self._value = new
                self._lease_pin = auth_snapshot(new)
                self._pending = None
                self._intent_pin = None
                return new
            except (ValueError, TypeError, AttributeError):
                self._drop()
                raise

    def abandon_ambiguous(self, intent: RefreshIntent) -> None:
        with self._lock:
            if self._pending is None or intent is not self._pending or self._guard is None:
                raise ObservedDenied("OBSERVED_REFRESH_HOLD")
            self._guard.abandon_ambiguous(intent)
            self._drop()

from scripts.mst_remote_mcp_http1219 import PendingInitialize, prepare_initialize

def observed_initialize(value: ObservedLease, request_id: int, now: datetime) -> PendingInitialize:
    """Wire-intent only. Caller responses, credentials and rights are not verified."""
    v = require_observed_lease(value)
    o = v.policy.registered.qualification.observed
    p = prepare_initialize(v.lease, request_id, now)
    if p.request.resource != discovery_provider(o.provider).resource:
        raise ObservedDenied("OBSERVED_INITIALIZE_DENIED")
    return p


def auth_snapshot(value: object, _depth: int = 0) -> object:
    """Detached primitive equality pin for bounded offline handles; never emit it."""
    allowed = (ObservedBundle, ObservedProvider, QualifiedMetadata, ObservedClient,
               ObservedTokenPolicy, ObservedAuthorization, ObservedPendingCode, ObservedLease,
               AuthorizationMetadata, AdvertisedCapabilities, RegistrationPolicy, RedirectBinding,
               RegistrationIntent, PublicClient, TokenPolicy, AuthorizationSession, CallbackCode,
               CodeExchangeIntent, TokenLease, SecretTokens, RefreshIntent)
    try:
        return offline_pin(value, allowed, depth=_depth)
    except (ValueError, TypeError, AttributeError):
        raise ObservedDenied("OBSERVED_BINDING_DENIED") from None
