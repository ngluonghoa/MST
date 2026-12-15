"""Public MCP metadata evidence, sanitized and non-authoritative; no credentials."""
from dataclasses import dataclass
import hashlib
import json
import re
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, MetadataNotFound, MetadataReader, discovery_provider,
    resource_metadata_urls, issuer_metadata_urls, resource_issuer,
    authorization_metadata, advertised_capabilities, decode_metadata, fetch_metadata,
    require_provider_url, bounded_json_wire_size,
)

class EvidenceDenied(ValueError):
    """Fixed diagnostic; never include remote response text."""

@dataclass(frozen=True)
class SelectedMetadata:
    url: str
    metadata: dict[str, object]

def select_metadata(urls: tuple[str,...], provider, reader: MetadataReader) -> SelectedMetadata:
    """Record exact successful candidate; only a missing resource permits fallback."""
    if not callable(reader):
        raise EvidenceDenied("METADATA_READER_DENIED")
    if (type(urls) is not tuple or not 1 <= len(urls) <= 3
            or any(type(url) is not str or not 1 <= len(url) <= 2048 for url in urls)
            or len(set(urls)) != len(urls)):
        raise EvidenceDenied("METADATA_CANDIDATES_DENIED")
    try:
        for url in urls:
            require_provider_url(url, provider)
    except DiscoveryError:
        raise EvidenceDenied("METADATA_SOURCE_DENIED") from None
    for url in urls:
        try:
            obj=reader(url,provider)
        except MetadataNotFound:
            continue
        if type(obj) is not dict:
            raise EvidenceDenied("METADATA_OBJECT_REQUIRED")
        # Reader-owned nested objects must not be aliased into selected evidence.
        try:
            bounded_json_wire_size(obj)
            detached = decode_metadata(canonical_bytes(obj))
        except (ValueError, TypeError, RecursionError):
            raise EvidenceDenied("METADATA_OBJECT_REQUIRED") from None
        return SelectedMetadata(url,detached)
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
    if (type(resource) is not SelectedMetadata or type(auth) is not SelectedMetadata
            or type(getattr(resource, "url", None)) is not str or type(getattr(auth, "url", None)) is not str
            or not 1 <= len(resource.url) <= 2048 or not 1 <= len(auth.url) <= 2048
            or type(getattr(resource, "metadata", None)) is not dict
            or type(getattr(auth, "metadata", None)) is not dict):
        raise EvidenceDenied("METADATA_SOURCE_DENIED")
    try:
        canonical_bytes(resource.metadata)
        canonical_bytes(auth.metadata)
    except EvidenceDenied:
        raise EvidenceDenied("METADATA_SOURCE_DENIED") from None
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
    # Keep the exact JSON key identity; JSON's implicit integer/bool/null key
    # conversion is not a canonical representation of caller-held evidence.
    budget = 65536
    text_budget = 65536
    def consume_text(value: str) -> None:
        nonlocal text_budget
        if len(value) > text_budget:
            raise EvidenceDenied("METADATA_CANONICAL_DENIED")
        utf8_size = len(value.encode("utf-8"))
        if utf8_size > text_budget:
            raise EvidenceDenied("METADATA_CANONICAL_DENIED")
        escaped_size = 0
        for ch in value:
            code = ord(ch)
            if ch in ('"', '\\', '\b', '\f', '\n', '\r', '\t'):
                escaped_size += 2
            elif code < 32 or code >= 127:
                escaped_size += 12 if code > 65535 else 6
            else:
                escaped_size += 1
            if escaped_size > text_budget:
                raise EvidenceDenied("METADATA_CANONICAL_DENIED")
        text_budget -= escaped_size
    def check(value: object, depth: int = 0) -> None:
        nonlocal budget, text_budget
        budget -= 1
        if depth > 64 or budget < 0:
            raise EvidenceDenied("METADATA_CANONICAL_DENIED")
        if type(value) is dict:
            for key, child in value.items():
                if type(key) is not str:
                    raise EvidenceDenied("METADATA_CANONICAL_DENIED")
                consume_text(key)
                check(child, depth + 1)
        elif type(value) in (list, tuple):
            for child in value:
                check(child, depth + 1)
        elif type(value) is str:
            consume_text(value)
        elif type(value) is int:
            digits = max(1, (value.bit_length() * 30103 + 99999) // 100000)
            text_budget -= digits + int(value < 0)
            if text_budget < 0:
                raise EvidenceDenied("METADATA_CANONICAL_DENIED")
        elif value is not None and type(value) not in (bool, float):
            raise EvidenceDenied("METADATA_CANONICAL_DENIED")
    try:
        if type(obj) is not dict:
            raise EvidenceDenied("METADATA_CANONICAL_DENIED")
        check(obj)
        bounded_json_wire_size(obj, allow_tuples=True)
        body = json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True,
                          allow_nan=False).encode("ascii")
        if not 0 < len(body) <= 65536:
            raise EvidenceDenied("METADATA_CANONICAL_DENIED")
        return body
    except (ValueError, TypeError, UnicodeError, RecursionError):
        raise EvidenceDenied("METADATA_CANONICAL_DENIED") from None

def metadata_receipt(name: str, reader: MetadataReader=fetch_metadata) -> dict:
    if type(name) is not str or name not in _PROVIDERS:
        raise EvidenceDenied("METADATA_RECEIPT_DENIED")
    try:
        r,a=selected_public_metadata(name,reader)
        projection=public_projection(name,r,a)
    except (DiscoveryError,EvidenceDenied):
        # No remote error text, URLs, body, or credentials in a failed report.
        return {"provider":name,"status":"HOLD","reason":"PUBLIC_METADATA_UNQUALIFIED"}
    return {"projection":projection,"projection_sha256":hashlib.sha256(canonical_bytes(projection)).hexdigest()}

def verify_receipt(receipt: dict, name: str) -> dict:
    """Structural/digest check, not an attestation of caller-provided provenance."""
    if type(receipt) is not dict or type(name) is not str or name not in _PROVIDERS:
        raise EvidenceDenied("METADATA_RECEIPT_DENIED")
    try:
        canonical_bytes(receipt)
    except EvidenceDenied:
        raise EvidenceDenied("METADATA_RECEIPT_DENIED") from None
    if receipt == {"provider":name,"status":"HOLD","reason":"PUBLIC_METADATA_UNQUALIFIED"}:
        return dict(receipt)
    if (set(receipt)!={"projection","projection_sha256"} or type(receipt["projection"]) is not dict
            or type(receipt["projection_sha256"]) is not str
            or not re.fullmatch(r"[0-9a-f]{64}", receipt["projection_sha256"])):
        raise EvidenceDenied("METADATA_RECEIPT_DENIED")
    p=receipt["projection"]
    try:
        expected=public_projection(name,SelectedMetadata(p["resource_url"],p["resource"]),
                                   SelectedMetadata(p["authorization_url"],p["authorization"]))
        expected_bytes = canonical_bytes(expected)
        actual_bytes = canonical_bytes(p)
        digest=hashlib.sha256(expected_bytes).hexdigest()
    except (DiscoveryError,EvidenceDenied,KeyError,TypeError,AttributeError,ValueError,RecursionError):
        raise EvidenceDenied("METADATA_RECEIPT_DENIED") from None
    if actual_bytes!=expected_bytes or receipt["projection_sha256"]!=digest:
        raise EvidenceDenied("METADATA_RECEIPT_DENIED")
    return expected

_PROVIDERS=("SSI","DNSE","VCBS")
_SCHEMA="mst.public_mcp.metadata.v1"

def _identity(run:int,attempt:int,checkout:str) -> None:
    if (type(run) is not int or not 1 <= run <= 2**63 - 1 or type(attempt) is not int or attempt!=1
            or type(checkout) is not str or not re.fullmatch(r"[0-9a-f]{40}",checkout)
            or checkout=="0"*40):
        raise EvidenceDenied("METADATA_RUN_IDENTITY_DENIED")

def build_bundle(run:int,attempt:int,checkout:str,reader:MetadataReader=fetch_metadata) -> dict:
    _identity(run,attempt,checkout)
    return {"schema":_SCHEMA,"run":run,"attempt":attempt,"checkout":checkout,
            "providers":[metadata_receipt(n,reader) for n in _PROVIDERS],
            "acceptance_authority":False}

def verify_bundle(body:bytes,run:int,attempt:int,checkout:str) -> tuple:
    _identity(run,attempt,checkout)
    try:
        b=decode_metadata(body)
    except DiscoveryError:
        raise EvidenceDenied("METADATA_BUNDLE_DENIED") from None
    if (set(b)!={"schema","run","attempt","checkout","providers","acceptance_authority"}
            or b["schema"]!=_SCHEMA or type(b["run"]) is not int or type(b["attempt"]) is not int
            or (b["run"],b["attempt"],b["checkout"])!=(run,attempt,checkout)
            or b["acceptance_authority"] is not False or not isinstance(b["providers"],list)
            or len(b["providers"])!=len(_PROVIDERS)):
        raise EvidenceDenied("METADATA_BUNDLE_DENIED")
    return tuple(verify_receipt(r,n) for n,r in zip(_PROVIDERS,b["providers"]))

def main() -> None:
    import os
    from pathlib import Path
    if (os.environ.get("GITHUB_REPOSITORY")!="ngluonghoa/MST"
            or os.environ.get("GITHUB_REPOSITORY_ID")!="1450356304"
            or os.environ.get("GITHUB_EVENT_NAME")!="workflow_dispatch"
            or os.environ.get("GITHUB_REF")!="refs/heads/main"):
        raise EvidenceDenied("METADATA_HOSTED_CONTEXT_DENIED")
    try:
        run=int(os.environ["GITHUB_RUN_ID"])
        attempt=int(os.environ["GITHUB_RUN_ATTEMPT"])
        checkout=os.environ["GITHUB_SHA"]
    except (ValueError,KeyError):
        raise EvidenceDenied("METADATA_RUN_IDENTITY_DENIED") from None
    body=canonical_bytes(build_bundle(run,attempt,checkout))
    verify_bundle(body,run,attempt,checkout)
    with Path("mst-public-mcp-metadata.json").open("xb") as f:
        f.write(body)
    print("Public metadata evidence exported; no authentication or market data.")

if __name__=="__main__":
    main()
