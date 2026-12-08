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
