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
