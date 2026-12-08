"""Public MCP metadata evidence, sanitized and non-authoritative; no credentials."""
from dataclasses import dataclass
import hashlib
import json
import re
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, MetadataNotFound, MetadataReader, discovery_provider,
    resource_metadata_urls, issuer_metadata_urls, resource_issuer,
    authorization_metadata, advertised_capabilities, decode_metadata, fetch_metadata,
)

class EvidenceDenied(ValueError):
    """Fixed diagnostic; never include remote response text."""

@dataclass(frozen=True)
class SelectedMetadata:
    url: str
    metadata: dict[str, object]

def select_metadata(urls: tuple[str,...], provider, reader: MetadataReader) -> SelectedMetadata:
    """Record exact successful candidate; only a missing resource permits fallback."""
    for url in urls:
        try:
            obj=reader(url,provider)
        except MetadataNotFound:
            continue
        if not isinstance(obj,dict):
            raise EvidenceDenied("METADATA_OBJECT_REQUIRED")
        return SelectedMetadata(url,obj)
    raise MetadataNotFound("METADATA_NOT_FOUND")

def selected_public_metadata(name: str, reader: MetadataReader=fetch_metadata):
    p=discovery_provider(name)
    resource=select_metadata(resource_metadata_urls(p),p,reader)
    issuer=resource_issuer(resource.metadata,p)
    auth=select_metadata(issuer_metadata_urls(issuer,p),p,reader)
    # Enforce same host and exact issuer before returning.
    authorization_metadata(auth.metadata,issuer,p)
    return resource,auth

def public_projection(name: str, resource: SelectedMetadata, auth: SelectedMetadata) -> dict:
    """Whitelist only public, verified URL fields and normalized advertised capabilities."""
    p=discovery_provider(name)
    issuer=resource_issuer(resource.metadata,p)
    e=authorization_metadata(auth.metadata,issuer,p)
    c=advertised_capabilities(auth.metadata,e)
    if resource.url not in resource_metadata_urls(p) or auth.url not in issuer_metadata_urls(issuer,p):
        raise EvidenceDenied("METADATA_SOURCE_DENIED")
    a={"issuer":e.issuer,"authorization_endpoint":e.authorization_endpoint,
       "token_endpoint":e.token_endpoint,
       "grant_types_supported":(["authorization_code"] if c.authorization_code else [])+
                               (["refresh_token"] if c.refresh_token else []),
       "response_types_supported":["code"] if c.authorization_code else [],
       "code_challenge_methods_supported":["S256"] if c.pkce_s256 else [],
       "token_endpoint_auth_methods_supported":["none"] if c.public_client else []}
    if e.registration_endpoint is not None:
        a["registration_endpoint"]=e.registration_endpoint
    return {"provider":name,"status":"PUBLIC_METADATA_ONLY",
            "resource_url":resource.url,"authorization_url":auth.url,
            "resource":{"resource":p.resource,"authorization_servers":[issuer]},
            "authorization":a,"authenticated":False,"live_market_data_read":False,
            "retention_authorized":False,"cache_publication_authorized":False,"trading_authorized":False}

def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True,
                      allow_nan=False).encode("ascii")

def metadata_receipt(name: str, reader: MetadataReader=fetch_metadata) -> dict:
    try:
        r,a=selected_public_metadata(name,reader)
        projection=public_projection(name,r,a)
    except (DiscoveryError,EvidenceDenied):
        # No remote error text, URLs, body, or credentials in a failed report.
        return {"provider":name,"status":"HOLD","reason":"PUBLIC_METADATA_UNQUALIFIED"}
    return {"projection":projection,"projection_sha256":hashlib.sha256(canonical_bytes(projection)).hexdigest()}

def verify_receipt(receipt: dict, name: str) -> dict:
    """Structural/digest check, not an attestation of caller-provided provenance."""
    if not isinstance(receipt,dict):
        raise EvidenceDenied("METADATA_RECEIPT_DENIED")
    if receipt == {"provider":name,"status":"HOLD","reason":"PUBLIC_METADATA_UNQUALIFIED"}:
        return receipt
    if set(receipt)!={"projection","projection_sha256"} or not isinstance(receipt["projection"],dict):
        raise EvidenceDenied("METADATA_RECEIPT_DENIED")
    p=receipt["projection"]
    try:
        expected=public_projection(name,SelectedMetadata(p["resource_url"],p["resource"]),
                                   SelectedMetadata(p["authorization_url"],p["authorization"]))
        digest=hashlib.sha256(canonical_bytes(expected)).hexdigest()
    except (DiscoveryError,EvidenceDenied,KeyError,TypeError,AttributeError,ValueError):
        raise EvidenceDenied("METADATA_RECEIPT_DENIED") from None
    if canonical_bytes(p)!=canonical_bytes(expected) or receipt["projection_sha256"]!=digest:
        raise EvidenceDenied("METADATA_RECEIPT_DENIED")
    return p
