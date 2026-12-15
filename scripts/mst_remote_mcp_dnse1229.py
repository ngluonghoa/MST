"""DNSE public-discovery-bound offline qualification; never dispatch or grant authority."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from threading import Lock
from scripts.mst_remote_mcp_pin1315 import offline_pin
from scripts.mst_remote_mcp_discovery1159 import (
    AdvertisedCapabilities, AuthorizationMetadata, decode_metadata, DiscoveryError,
    discovery_provider, resource_issuer, authorization_metadata, advertised_capabilities,
)

class QualificationDenied(ValueError):
    """Fixed diagnostic, never remote response text."""

DISCOVERY_RUN = 47874269270
DISCOVERY_JOB = 146821653133
DISCOVERY_CHECKOUT = "76e69ddae524593cf1dc59cd9ce0e423d57766cb"
_FLAGS = ("authenticated", "live_market_data_read", "retention_authorized",
          "cache_publication_authorized", "trading_authorized")
_CAPS = ("authorization_code", "dynamic_registration", "pkce_s256",
         "public_client", "refresh_token")

@dataclass(frozen=True)
class DiscoveryObservation:
    run: int
    job: int
    checkout: str
    capabilities: AdvertisedCapabilities
    # These fields describe public metadata only, not authenticated qualification.
    authenticated: bool = field(default=False, init=False)
    trading_authorized: bool = field(default=False, init=False)

def dnse_observation(run: int, job: int, checkout: str, body: bytes) -> DiscoveryObservation:
    """Parse the independently inspected sanitized run; caller bytes are not attestation."""
    if (type(run) is not int or type(job) is not int or type(checkout) is not str
            or (run, job, checkout) != (DISCOVERY_RUN, DISCOVERY_JOB, DISCOVERY_CHECKOUT)):
        raise QualificationDenied("DISCOVERY_IDENTITY_DENIED")
    try:
        obj = decode_metadata(body)
    except DiscoveryError:
        raise QualificationDenied("DISCOVERY_REPORT_DENIED") from None
    rows = obj.get("providers")
    if (set(obj) != {"schema", "providers"} or obj["schema"] != "mst.remote_mcp.discovery.v1"
            or not isinstance(rows, list) or len(rows) != 3):
        raise QualificationDenied("DISCOVERY_REPORT_DENIED")
    expected = ("SSI", "DNSE", "VCBS")
    for name, row in zip(expected, rows):
        if (not isinstance(row, dict) or row.get("provider") != name
                or any(row.get(k) is not False for k in _FLAGS)):
            raise QualificationDenied("DISCOVERY_REPORT_DENIED")
    dnse = rows[1]
    caps = dnse.get("advertised")
    if (dnse.get("status") != "METADATA_ONLY_UNVERIFIED"
            or set(dnse) != {"provider", "status", "advertised", *_FLAGS}
            or not isinstance(caps, dict) or set(caps) != set(_CAPS)
            or any(caps[k] is not True for k in _CAPS)):
        raise QualificationDenied("DNSE_CAPABILITY_UNVERIFIED")
    return DiscoveryObservation(run, job, checkout, AdvertisedCapabilities(**caps))

@dataclass(frozen=True)
class DnseQualification:
    observation: DiscoveryObservation
    endpoints: AuthorizationMetadata
    capabilities: AdvertisedCapabilities

def require_discovery_observation(observation: DiscoveryObservation) -> DiscoveryObservation:
    try:
        if (type(observation) is not DiscoveryObservation
                or type(observation.run) is not int or type(observation.job) is not int
                or type(observation.checkout) is not str
                or (observation.run, observation.job, observation.checkout) !=
                (DISCOVERY_RUN, DISCOVERY_JOB, DISCOVERY_CHECKOUT)
                or type(observation.capabilities) is not AdvertisedCapabilities
                or any(getattr(observation.capabilities, k) is not True for k in _CAPS)
                or observation.authenticated is not False or observation.trading_authorized is not False):
            raise QualificationDenied("DISCOVERY_IDENTITY_DENIED")
    except AttributeError:
        raise QualificationDenied("DISCOVERY_IDENTITY_DENIED") from None
    return observation


def qualify_metadata(observation: DiscoveryObservation, resource: bytes, authorization: bytes) -> DnseQualification:
    """Require freshly supplied raw metadata; this does not authenticate its transport."""
    require_discovery_observation(observation)
    p = discovery_provider("DNSE")
    try:
        issuer = resource_issuer(decode_metadata(resource), p)
        raw = decode_metadata(authorization)
        endpoints = authorization_metadata(raw, issuer, p)
        caps = advertised_capabilities(raw, endpoints)
    except DiscoveryError:
        raise QualificationDenied("DNSE_METADATA_DENIED") from None
    if caps != observation.capabilities:
        raise QualificationDenied("DNSE_CAPABILITY_DRIFT")
    return DnseQualification(observation, endpoints, caps)

from scripts.mst_remote_mcp_dcr1199 import (
    RegistrationPolicy, RedirectBinding, RegistrationIntent, RegistrationGuard,
    prepare_registration, registered_client, require_registration_binding,
)

def registration_binding(q: DnseQualification, redirect_uri: str, *,
                         allow_refresh: bool = False) -> RedirectBinding:
    """Explicit policy, no network or approval claim."""
    if (type(q) is not DnseQualification
            or not {"observation", "endpoints", "capabilities"} <= vars(q).keys()
            or type(q.endpoints) is not AuthorizationMetadata
            or type(q.capabilities) is not AdvertisedCapabilities
            or not set(_CAPS) <= vars(q.capabilities).keys()
            or any(getattr(q.capabilities, k) is not True for k in _CAPS)):
        raise QualificationDenied("DNSE_QUALIFICATION_DENIED")
    require_discovery_observation(q.observation)
    if q.capabilities != q.observation.capabilities:
        raise QualificationDenied("DNSE_QUALIFICATION_DENIED")
    return RedirectBinding(RegistrationPolicy("DNSE",q.endpoints,q.capabilities,allow_refresh),redirect_uri)

from scripts.mst_remote_mcp_token1179 import (
    TokenPolicy, TokenLease, initial_lease, scoped_authorization_url,
    scoped_code_exchange, InMemoryRefreshGuard, require_token_lease, require_token_policy,
)
from scripts.mst_remote_mcp_oauth1169 import (
    AuthorizationSession, CallbackConsumer, CallbackCode, CodeExchangeIntent, new_session,
)

def registered_token_policy(q: DnseQualification, intent: RegistrationIntent,
                            status: int, content_type: str, body: bytes, *,
                            requested_scopes: str, allow_refresh: bool = False) -> TokenPolicy:
    """Caller-reviewed exact scope names; fictional or caller bytes confer no rights."""
    if (type(intent) is not RegistrationIntent
            or not {"binding", "endpoint", "body", "content_type"} <= vars(intent).keys()
            or type(intent.binding) is not RedirectBinding
            or type(intent.endpoint) is not str or type(intent.body) is not bytes
            or type(intent.content_type) is not str):
        raise QualificationDenied("DNSE_REGISTRATION_BINDING_DENIED")
    try:
        require_registration_binding(intent.binding)
    except (ValueError, TypeError, AttributeError):
        raise QualificationDenied("DNSE_REGISTRATION_BINDING_DENIED") from None
    expected = registration_binding(q,intent.binding.redirect_uri,allow_refresh=allow_refresh)
    if intent != prepare_registration(expected):
        raise QualificationDenied("DNSE_REGISTRATION_BINDING_DENIED")
    client = registered_client(intent,status,content_type,body)
    return TokenPolicy(client,requested_scopes,allow_refresh)

@dataclass(frozen=True)
class AuthorizationIntent:
    policy: TokenPolicy
    session: AuthorizationSession = field(repr=False)
    url: str = field(repr=False)

def prepare_dnse_authorization(policy: TokenPolicy, now: datetime, *,
                               ttl_seconds: int = 300) -> AuthorizationIntent:
    try:
        require_token_policy(policy)
    except (ValueError, TypeError, AttributeError):
        raise QualificationDenied("DNSE_TOKEN_POLICY_DENIED") from None
    if policy.client.provider != "DNSE":
        raise QualificationDenied("DNSE_TOKEN_POLICY_DENIED")
    s = new_session(policy.client,now,ttl_seconds)
    return AuthorizationIntent(policy,s,scoped_authorization_url(policy,s,now))

def require_authorization_intent(intent: AuthorizationIntent, now: datetime) -> None:
    if (type(intent) is not AuthorizationIntent
            or not {"policy", "session", "url"} <= vars(intent).keys()
            or type(intent.policy) is not TokenPolicy
            or type(intent.session) is not AuthorizationSession
            or type(intent.url) is not str):
        raise QualificationDenied("DNSE_AUTHORIZATION_BINDING_DENIED")
    try:
        require_token_policy(intent.policy)
        if (intent.policy.client.provider != "DNSE"
                or intent.url != scoped_authorization_url(intent.policy,intent.session,now)):
            raise QualificationDenied("DNSE_AUTHORIZATION_BINDING_DENIED")
    except (ValueError, TypeError, AttributeError):
        raise QualificationDenied("DNSE_AUTHORIZATION_BINDING_DENIED") from None

@dataclass(frozen=True)
class PendingCodeExchange:
    result: CallbackCode = field(repr=False)
    exchange: CodeExchangeIntent = field(repr=False)

class DnseCodeGuard:
    """Single-process one-use exchange intent and response binding, no POST."""
    def __init__(self, intent: AuthorizationIntent, now: datetime):
        require_authorization_intent(intent,now)
        self._intent = intent
        self._authorization_pin = self._snapshot(intent)
        self._consumer = CallbackConsumer(intent.session)
        self._pending = None
        self._pending_pin = None
        self._closed = False
        self._last_now = now
        self._lock = Lock()

    @staticmethod
    def _snapshot(value: object) -> tuple:
        from scripts.mst_remote_mcp_oauth1169 import PublicClient
        return offline_pin(value, (AuthorizationIntent, TokenPolicy, AuthorizationSession, PublicClient,
                                   PendingCodeExchange, CallbackCode, CodeExchangeIntent), allow_tuples=True)

    def _drop(self) -> None:
        self._closed = True
        self._pending = None
        self._pending_pin = None
        self._authorization_pin = None
        self._intent = None
        self._consumer = None
        self._last_now = None

    def _check_authorization(self, now: datetime) -> None:
        try:
            if (type(now) is not datetime or now.tzinfo is not timezone.utc
                    or self._last_now is None or now < self._last_now):
                raise QualificationDenied("DNSE_CODE_CLOCK_ROLLBACK")
            self._last_now = now
            if self._authorization_pin != self._snapshot(self._intent):
                raise QualificationDenied("DNSE_AUTHORIZATION_DRIFT")
            require_authorization_intent(self._intent, now)
        except (ValueError, TypeError, AttributeError):
            self._drop()
            raise QualificationDenied("DNSE_AUTHORIZATION_DRIFT") from None

    def begin(self, callback: str, now: datetime) -> PendingCodeExchange:
        with self._lock:
            if self._closed or self._pending is not None:
                raise QualificationDenied("DNSE_CODE_GUARD_HOLD")
            self._check_authorization(now)
            result = self._consumer.consume(callback,now,require_issuer=True)
            try:
                self._pending = PendingCodeExchange(result,scoped_code_exchange(self._intent.policy,result,now))
                self._pending_pin = self._snapshot(self._pending)
                return self._pending
            except (ValueError, TypeError, AttributeError):
                self._drop()
                raise QualificationDenied("DNSE_EXCHANGE_BINDING_DENIED") from None

    def complete(self, pending: PendingCodeExchange, body: bytes, now: datetime) -> TokenLease:
        with self._lock:
            if self._closed or self._pending is None or pending is not self._pending:
                raise QualificationDenied("DNSE_CODE_GUARD_HOLD")
            self._check_authorization(now)
            self._closed = True
            self._pending = None
            self._authorization_pin = None
            pin = self._pending_pin
            self._pending_pin = None
            try:
                try:
                    if (pin != self._snapshot(pending)
                            or pending.exchange != scoped_code_exchange(self._intent.policy,pending.result,now)):
                        raise QualificationDenied("DNSE_EXCHANGE_BINDING_DENIED")
                except (ValueError, TypeError, AttributeError):
                    raise QualificationDenied("DNSE_EXCHANGE_BINDING_DENIED") from None
                return initial_lease(self._intent.policy,pending.result,body,now)
            finally:
                self._drop()

    def abandon_ambiguous(self, pending: PendingCodeExchange) -> None:
        with self._lock:
            if self._closed or self._pending is None or pending is not self._pending:
                raise QualificationDenied("DNSE_CODE_GUARD_HOLD")
            self._drop()

def dnse_refresh_guard(q: DnseQualification, lease: TokenLease) -> InMemoryRefreshGuard:
    """Refresh only if the observed capability, endpoints and lease all agree."""
    try:
        require_token_lease(lease)
    except (ValueError, TypeError, AttributeError):
        raise QualificationDenied("DNSE_REFRESH_DENIED") from None
    if not lease.policy.allow_refresh:
        raise QualificationDenied("DNSE_REFRESH_DENIED")
    c = lease.policy.client
    b = registration_binding(q,c.redirect_uri,allow_refresh=True)
    e = b.policy.endpoints
    if (c.provider != "DNSE" or c.resource != discovery_provider("DNSE").resource
            or (c.issuer,c.authorization_endpoint,c.token_endpoint) !=
               (e.issuer,e.authorization_endpoint,e.token_endpoint)
            or lease.secrets.refresh_token is None):
        raise QualificationDenied("DNSE_REFRESH_BINDING_DENIED")
    return InMemoryRefreshGuard(lease)
