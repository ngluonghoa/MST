"""Observed public metadata qualification, offline only; no transport or authority."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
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
            or (run, job, artifact, checkout) != (RUN, JOB, ARTIFACT, CHECKOUT)
            or not isinstance(body, bytes) or sha256(body).hexdigest() != BODY_SHA256):
        raise ObservedDenied("OBSERVED_IDENTITY_DENIED")
    try:
        verify_bundle(body, run, 1, checkout)
    except (EvidenceDenied, DiscoveryError):
        raise ObservedDenied("OBSERVED_BUNDLE_DENIED") from None
    return ObservedBundle(run, job, artifact, checkout, body)

def require_bundle(bundle: ObservedBundle) -> ObservedBundle:
    if not isinstance(bundle, ObservedBundle):
        raise ObservedDenied("OBSERVED_BUNDLE_DENIED")
    return observed_bundle(bundle.run, bundle.job, bundle.artifact, bundle.checkout, bundle.body)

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
    if name not in ("DNSE", "VCBS"):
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
    if (not isinstance(observed, ObservedProvider)
            or observed != observed_provider(observed.bundle, observed.provider)):
        raise ObservedDenied("OBSERVED_PROVIDER_DENIED")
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
    if (resource_url, authorization_url) != (o.resource_url, o.authorization_url):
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
    if not isinstance(q, QualifiedMetadata):
        raise ObservedDenied("OBSERVED_QUALIFICATION_DENIED")
    return qualify_observed(q.observed, q.observed.resource_url, q.resource,
                            q.observed.authorization_url, q.authorization)

from scripts.mst_remote_mcp_dcr1199 import (
    RegistrationPolicy, RedirectBinding, RegistrationIntent, RegistrationGuard,
    prepare_registration,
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
