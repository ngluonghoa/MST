"""VCBS/DNSE dynamic client registration offline contract; no network or authority."""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import re
from threading import Lock

from scripts.mst_remote_mcp_discovery1159 import (
    AdvertisedCapabilities, AuthorizationMetadata, DiscoveryError, decode_metadata,
    remote_provider, require_provider_url, require_utf8_media_type, bounded_json_wire_size,
)
from scripts.mst_remote_mcp_oauth1169 import PublicClient, callback_uri, bind_public_client
from scripts.mst_remote_mcp_pin1315 import offline_pin


class RegistrationDenied(ValueError):
    """Fixed diagnostic only."""


@dataclass(frozen=True)
class RegistrationPolicy:
    """Caller-reviewed metadata, never proof of consent or endpoint ownership."""
    provider: str
    endpoints: AuthorizationMetadata
    capabilities: AdvertisedCapabilities
    allow_refresh: bool = False

    def __post_init__(self):
        if (type(self.provider) is not str or self.provider not in ("VCBS", "DNSE")
                or type(self.endpoints) is not AuthorizationMetadata):
            raise RegistrationDenied("REGISTRATION_PROVIDER_DENIED")
        p = remote_provider(self.provider)
        e = self.endpoints
        if any(type(getattr(e, key, None)) is not str for key in
               ("issuer", "authorization_endpoint", "token_endpoint", "registration_endpoint")):
            raise RegistrationDenied("REGISTRATION_ENDPOINT_DENIED")
        for url in (e.issuer, e.authorization_endpoint, e.token_endpoint, e.registration_endpoint):
            try:
                require_provider_url(url, p)
            except DiscoveryError:
                raise RegistrationDenied("REGISTRATION_ENDPOINT_DENIED") from None
        if len({e.authorization_endpoint, e.token_endpoint, e.registration_endpoint}) != 3:
            raise RegistrationDenied("REGISTRATION_ENDPOINT_COLLISION")
        c = self.capabilities
        if type(c) is not AdvertisedCapabilities or type(getattr(c, "refresh_token", None)) is not bool or not all(
            getattr(c, k, None) is True for k in ("authorization_code", "pkce_s256", "dynamic_registration", "public_client")
        ):
            raise RegistrationDenied("REGISTRATION_CAPABILITY_UNVERIFIED")
        if ("allow_refresh" not in vars(self) or type(self.allow_refresh) is not bool or (self.allow_refresh and
                (self.provider != "DNSE" or c.refresh_token is not True))):
            raise RegistrationDenied("REGISTRATION_REFRESH_DENIED")

@dataclass(frozen=True)
class RedirectBinding:
    policy: RegistrationPolicy
    redirect_uri: str

    def __post_init__(self):
        if type(self.policy) is not RegistrationPolicy:
            raise RegistrationDenied("REGISTRATION_POLICY_REQUIRED")
        RegistrationPolicy.__post_init__(self.policy)
        callback_uri(self.redirect_uri)

def require_registration_binding(binding: RedirectBinding) -> RedirectBinding:
    try:
        if (type(binding) is not RedirectBinding or type(binding.policy) is not RegistrationPolicy
                or type(binding.policy.endpoints) is not AuthorizationMetadata
                or type(binding.policy.capabilities) is not AdvertisedCapabilities
                or type(binding.redirect_uri) is not str or type(binding.policy.provider) is not str):
            raise RegistrationDenied("REDIRECT_BINDING_REQUIRED")
        RegistrationPolicy.__post_init__(binding.policy)
        RedirectBinding.__post_init__(binding)
    except (ValueError, TypeError, AttributeError):
        raise RegistrationDenied("REDIRECT_BINDING_REQUIRED") from None
    return binding


def registration_metadata(binding: RedirectBinding) -> dict[str, object]:
    require_registration_binding(binding)
    return {
        "client_name": "MST",
        "redirect_uris": [binding.redirect_uri],
        "grant_types": ["authorization_code", "refresh_token"] if binding.policy.allow_refresh else ["authorization_code"],
        "response_types": ["code"],
        "token_endpoint_auth_method": "none",
    }

@dataclass(frozen=True)
class RegistrationIntent:
    binding: RedirectBinding
    endpoint: str
    body: bytes = field(repr=False)
    content_type: str = "application/json"

def prepare_registration(binding: RedirectBinding) -> RegistrationIntent:
    body = json.dumps(registration_metadata(binding), sort_keys=True, separators=(",", ":")).encode("ascii")
    if len(body)>8192:
        raise RegistrationDenied("REGISTRATION_BODY_DENIED")
    return RegistrationIntent(binding, binding.policy.endpoints.registration_endpoint, body)

def registration_response(status: int, content_type: str, body: bytes) -> dict[str, object]:
    if type(status) is not int or status != 201:
        raise RegistrationDenied("REGISTRATION_STATUS_DENIED")
    try:
        require_utf8_media_type(content_type, ("application/json",))
    except DiscoveryError:
        raise RegistrationDenied("REGISTRATION_CONTENT_DENIED") from None
    try:
        obj=decode_metadata(body)
    except DiscoveryError:
        raise RegistrationDenied("REGISTRATION_RESPONSE_INVALID") from None
    if any(k in obj for k in ("error", "error_description", "error_uri")):
        raise RegistrationDenied("REGISTRATION_RESPONSE_DENIED")
    return obj

def registered_client_id(obj: dict[str, object]) -> str:
    if type(obj) is not dict or len(obj) > 65536 or any(type(key) is not str for key in obj):
        raise RegistrationDenied("REGISTRATION_RESPONSE_INVALID")
    if any(k in obj for k in ("error", "error_description", "error_uri")):
        raise RegistrationDenied("REGISTRATION_RESPONSE_DENIED")
    value=obj.get("client_id")
    if type(value) is not str or not re.fullmatch(r"[A-Za-z0-9._~-]{1,256}",value):
        raise RegistrationDenied("REGISTRATION_CLIENT_ID_DENIED")
    # This subset cannot safely retain or use confidential or management credentials.
    if any(k in obj for k in ("client_secret","client_secret_expires_at","registration_access_token","registration_client_uri")):
        raise RegistrationDenied("REGISTRATION_CREDENTIAL_UNSUPPORTED")
    try:
        bounded_json_wire_size(obj)
    except DiscoveryError:
        raise RegistrationDenied("REGISTRATION_RESPONSE_INVALID") from None
    return value

def validate_registration_echo(binding: RedirectBinding, obj: dict[str, object]) -> None:
    expected=registration_metadata(binding)
    if type(obj) is not dict or len(obj) > 65536 or any(type(key) is not str for key in obj):
        raise RegistrationDenied("REGISTRATION_ECHO_MISMATCH")
    if any(k in obj for k in ("error", "error_description", "error_uri")):
        raise RegistrationDenied("REGISTRATION_ECHO_MISMATCH")
    try:
        bounded_json_wire_size(obj)
    except DiscoveryError:
        raise RegistrationDenied("REGISTRATION_ECHO_MISMATCH") from None
    for key in ("redirect_uris","grant_types","response_types","token_endpoint_auth_method"):
        value = obj.get(key)
        if type(expected[key]) is list:
            if (type(value) is not list or len(value) != len(expected[key])
                    or any(type(item) is not str for item in value)):
                raise RegistrationDenied("REGISTRATION_ECHO_MISMATCH")
        elif type(value) is not str:
            raise RegistrationDenied("REGISTRATION_ECHO_MISMATCH")
        if value != expected[key]:
            raise RegistrationDenied("REGISTRATION_ECHO_MISMATCH")

def registered_client(intent: RegistrationIntent, status: int, content_type: str, body: bytes) -> PublicClient:
    """Offline parser: caller bytes do not attest transport provenance."""
    if (type(intent) is not RegistrationIntent or type(getattr(intent, "body", None)) is not bytes
            or type(getattr(intent, "endpoint", None)) is not str
            or "content_type" not in vars(intent) or type(intent.content_type) is not str
            or type(getattr(intent, "binding", None)) is not RedirectBinding
            or intent!=prepare_registration(intent.binding)):
        raise RegistrationDenied("REGISTRATION_INTENT_MISMATCH")
    obj=registration_response(status,content_type,body)
    client_id=registered_client_id(obj)
    validate_registration_echo(intent.binding,obj)
    policy=intent.binding.policy
    return bind_public_client(policy.provider,policy.endpoints,policy.capabilities,client_id,intent.binding.redirect_uri)

@dataclass(frozen=True)
class RegistrationReceipt:
    provider: str
    resource: str
    request_sha256: str
    status: str = "OFFLINE_RESPONSE_VALIDATED"
    authenticated: bool = False
    live_market_data_read: bool = False
    retention_authorized: bool = False
    cache_publication_authorized: bool = False
    trading_authorized: bool = False

def registration_receipt(intent: RegistrationIntent, status: int, content_type: str, body: bytes) -> RegistrationReceipt:
    client=registered_client(intent,status,content_type,body)
    return RegistrationReceipt(client.provider,client.resource,hashlib.sha256(intent.body).hexdigest())

class RegistrationGuard:
    """Process-local one-use latch; no durable storage, retry or network."""
    def __init__(self,binding: RedirectBinding):
        self._intent=prepare_registration(binding)
        self._pin: tuple | None = self._snapshot(self._intent)
        self._lock=Lock()
        self._started=False
        self._finished=False

    @staticmethod
    def _snapshot(intent: RegistrationIntent) -> tuple:
        return offline_pin(intent, (RegistrationIntent, RedirectBinding, RegistrationPolicy,
                                    AuthorizationMetadata, AdvertisedCapabilities))

    def _check(self) -> None:
        try:
            if self._pin != self._snapshot(self._intent):
                raise RegistrationDenied("REGISTRATION_BINDING_DRIFT")
        except (ValueError, TypeError, AttributeError):
            self._started = True
            self._finished = True
            self._pin = None
            self._intent = None
            raise RegistrationDenied("REGISTRATION_BINDING_DRIFT") from None

    def begin(self) -> RegistrationIntent:
        with self._lock:
            if self._started:
                raise RegistrationDenied("REGISTRATION_ALREADY_STARTED")
            self._check()
            self._started=True
            return self._intent

    def complete(self,intent: RegistrationIntent,status: int,content_type: str,body: bytes) -> PublicClient:
        with self._lock:
            if not self._started or self._finished or intent is not self._intent:
                raise RegistrationDenied("REGISTRATION_GUARD_HOLD")
            self._finished=True
            try:
                self._check()
                return registered_client(intent,status,content_type,body)
            finally:
                self._pin = None
                self._intent = None

    def abandon_ambiguous(self,intent: RegistrationIntent) -> None:
        with self._lock:
            if not self._started or self._finished or intent is not self._intent:
                raise RegistrationDenied("REGISTRATION_GUARD_HOLD")
            self._finished=True
            self._pin = None
            self._intent = None
