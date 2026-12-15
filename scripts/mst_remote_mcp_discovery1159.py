"""MST Cloud MCP discovery only; no credentials, tool calls, or data storage."""
from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlsplit
import json
import http.client
import re
import math
from typing import Callable


class DiscoveryError(ValueError):
    """Fixed, non-sensitive failure code."""


@dataclass(frozen=True)
class RemoteProvider:
    name: str
    resource: str
    host: str


_PROVIDERS = {
    "SSI": ("https://mcp.ssi.com.vn/mcp", "mcp.ssi.com.vn"),
    "DNSE": ("https://mcp.dnse.com.vn/mcp", "mcp.dnse.com.vn"),
    "VCBS": ("https://ai.vcbs.com.vn/api/mcp", "ai.vcbs.com.vn"),
}


def remote_provider(name: str) -> RemoteProvider:
    """Offline request-intent registry; no live provider authorization."""
    if type(name) is not str or not 1 <= len(name) <= max(map(len, _PROVIDERS)) or name not in _PROVIDERS:
        raise DiscoveryError("PROVIDER_ENDPOINT_UNVERIFIED")
    resource, host = _PROVIDERS[name]
    return RemoteProvider(name, resource, host)


def discovery_provider(name: str) -> RemoteProvider:
    """Public metadata endpoint registry; no credentials or dispatch."""
    return remote_provider(name)

def require_provider_url(value: str, provider: RemoteProvider) -> str:
    """Conservative same-host policy; cross-host issuers require a reviewed pin."""
    if (type(provider) is not RemoteProvider or type(getattr(provider, "name", None)) is not str
            or type(getattr(provider, "resource", None)) is not str
            or type(getattr(provider, "host", None)) is not str
            or provider != remote_provider(provider.name)):
        raise DiscoveryError("PROVIDER_ENDPOINT_UNVERIFIED")
    if type(value) is not str or not value.isascii() or len(value) > 2048:
        raise DiscoveryError("URL_DENIED")
    if any(ord(ch) <= 32 or ord(ch) == 127 for ch in value):
        raise DiscoveryError("URL_DENIED")
    try:
        parts = urlsplit(value)
    except ValueError:
        raise DiscoveryError("URL_DENIED") from None
    if (parts.scheme != "https" or parts.netloc != provider.host
            or not re.fullmatch(r"[A-Za-z0-9._~/-]*", parts.path)
            or parts.query or parts.fragment or "?" in value or "#" in value
            or any(ch in parts.path for ch in ("%", "\\", "//"))
            or any(seg in (".", "..") for seg in parts.path.split("/"))):
        raise DiscoveryError("URL_DENIED")
    return value


def resource_metadata_urls(provider: RemoteProvider) -> tuple[str, ...]:
    """Try path-specific metadata before the root fallback."""
    if type(provider) is not RemoteProvider or not hasattr(provider, "resource"):
        raise DiscoveryError("PROVIDER_ENDPOINT_UNVERIFIED")
    endpoint = urlsplit(require_provider_url(provider.resource, provider))
    prefix = f"https://{provider.host}/.well-known/oauth-protected-resource"
    return (prefix + endpoint.path, prefix)


_MAX_METADATA_BYTES = 65536



def bounded_json_wire_size(obj: object, *, allow_tuples: bool = False) -> int:
    """Exact bounded compact ASCII JSON size before allocating a whole body."""
    remaining = _MAX_METADATA_BYTES
    nodes = 65536

    def charge(size: int) -> None:
        nonlocal remaining
        remaining -= size
        if remaining < 0:
            raise DiscoveryError("METADATA_SIZE_DENIED")

    def text(value: str) -> None:
        if len(value) > remaining:
            raise DiscoveryError("METADATA_SIZE_DENIED")
        try:
            value.encode("utf-8")
        except UnicodeError:
            raise DiscoveryError("METADATA_INVALID_JSON") from None
        charge(len(json.dumps(value, ensure_ascii=True)))

    def visit(value: object, depth: int) -> None:
        nonlocal nodes
        nodes -= 1
        if depth > 64 or nodes < 0:
            raise DiscoveryError("METADATA_INVALID_JSON")
        kind = type(value)
        if kind is dict:
            charge(2 + max(0, len(value) - 1) + len(value))
            for key, child in value.items():
                if type(key) is not str:
                    raise DiscoveryError("METADATA_INVALID_JSON")
                text(key)
                visit(child, depth + 1)
        elif kind is list or (allow_tuples and kind is tuple):
            charge(2 + max(0, len(value) - 1))
            for child in value:
                visit(child, depth + 1)
        elif kind is str:
            text(value)
        elif kind is int:
            if value.bit_length() > 14280:
                raise DiscoveryError("METADATA_SIZE_DENIED")
            charge(len(str(value)))
        elif kind is float:
            if not math.isfinite(value):
                raise DiscoveryError("METADATA_INVALID_JSON")
            charge(len(repr(value)))
        elif kind is bool:
            charge(4 if value else 5)
        elif value is None:
            charge(4)
        else:
            raise DiscoveryError("METADATA_INVALID_JSON")

    visit(obj, 0)
    return _MAX_METADATA_BYTES - remaining


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise DiscoveryError("METADATA_DUPLICATE_KEY")
        result[key] = value
    return result


def _invalid_constant(value: str) -> object:
    raise DiscoveryError("METADATA_INVALID_JSON")


def _finite_float(value: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise DiscoveryError("METADATA_INVALID_JSON")
    return result


def decode_metadata(body: bytes) -> dict[str, object]:
    if type(body) is not bytes or not 0 < len(body) <= _MAX_METADATA_BYTES:
        raise DiscoveryError("METADATA_SIZE_DENIED")
    try:
        obj = json.loads(body.decode("utf-8"), object_pairs_hook=_unique_object,
                         parse_constant=_invalid_constant, parse_float=_finite_float)
    except DiscoveryError:
        raise
    except (UnicodeError, ValueError, RecursionError):
        raise DiscoveryError("METADATA_INVALID_JSON") from None
    if not isinstance(obj, dict):
        raise DiscoveryError("METADATA_OBJECT_REQUIRED")
    # JSON escape sequences can decode to lone surrogates despite valid UTF-8 input.
    # Reject them in both keys and values before any downstream canonical encoding.
    pending: list[tuple[object, int]] = [(obj, 0)]
    try:
        while pending:
            value, depth = pending.pop()
            if depth > 64:
                raise DiscoveryError("METADATA_INVALID_JSON")
            if isinstance(value, str):
                value.encode("utf-8")
            elif isinstance(value, dict):
                for key in value:
                    key.encode("utf-8")
                pending.extend((child, depth + 1) for child in value.values())
            elif isinstance(value, list):
                pending.extend((child, depth + 1) for child in value)
    except UnicodeError:
        raise DiscoveryError("METADATA_INVALID_JSON") from None
    return obj


def resource_issuer(metadata: dict[str, object], provider: RemoteProvider) -> str:
    if type(provider) is not RemoteProvider or not hasattr(provider, "resource"):
        raise DiscoveryError("PROVIDER_ENDPOINT_UNVERIFIED")
    require_provider_url(provider.resource, provider)
    if type(metadata) is not dict or len(metadata) > _MAX_METADATA_BYTES or any(type(k) is not str for k in metadata):
        raise DiscoveryError("METADATA_OBJECT_REQUIRED")
    bounded_json_wire_size(metadata)
    if type(metadata.get("resource")) is not str or metadata["resource"] != provider.resource:
        raise DiscoveryError("RESOURCE_IDENTITY_MISMATCH")
    servers = metadata.get("authorization_servers")
    if (type(servers) is not list or len(servers) != 1
            or type(servers[0]) is not str):
        raise DiscoveryError("ISSUER_SELECTION_UNVERIFIED")
    return require_provider_url(servers[0], provider)


def issuer_metadata_urls(issuer: str, provider: RemoteProvider) -> tuple[str, ...]:
    parts = urlsplit(require_provider_url(issuer, provider))
    origin = f"https://{provider.host}"
    path = parts.path.rstrip("/")
    candidates = (origin + "/.well-known/oauth-authorization-server" + path,
                  origin + "/.well-known/openid-configuration" + path,
                  origin + path + "/.well-known/openid-configuration")
    return tuple(require_provider_url(url, provider) for url in dict.fromkeys(candidates))


@dataclass(frozen=True)
class AuthorizationMetadata:
    issuer: str
    authorization_endpoint: str
    token_endpoint: str
    registration_endpoint: str | None


def _required_url(metadata: dict[str, object], key: str, provider: RemoteProvider) -> str:
    value = metadata.get(key)
    if not isinstance(value, str):
        raise DiscoveryError("AUTHORIZATION_METADATA_INCOMPLETE")
    return require_provider_url(value, provider)


def authorization_metadata(metadata: dict[str, object], issuer: str,
                           provider: RemoteProvider) -> AuthorizationMetadata:
    require_provider_url(issuer, provider)
    if type(metadata) is not dict or len(metadata) > _MAX_METADATA_BYTES or any(type(k) is not str for k in metadata):
        raise DiscoveryError("METADATA_OBJECT_REQUIRED")
    bounded_json_wire_size(metadata)
    if type(metadata.get("issuer")) is not str or metadata["issuer"] != issuer:
        raise DiscoveryError("ISSUER_IDENTITY_MISMATCH")
    registration = None
    if "registration_endpoint" in metadata:
        registration = _required_url(metadata, "registration_endpoint", provider)
    authorization = _required_url(metadata, "authorization_endpoint", provider)
    token = _required_url(metadata, "token_endpoint", provider)
    if len({authorization, token} | ({registration} if registration else set())) != (3 if registration else 2):
        raise DiscoveryError("AUTHORIZATION_ENDPOINT_COLLISION")
    return AuthorizationMetadata(issuer, authorization, token, registration)


@dataclass(frozen=True)
class AdvertisedCapabilities:
    authorization_code: bool
    pkce_s256: bool
    dynamic_registration: bool
    refresh_token: bool
    public_client: bool


def _advertised(metadata: dict[str, object], key: str, value: str) -> bool:
    if key not in metadata:
        return False
    items = metadata[key]
    if (type(items) is not list or len(items) > 100
            or any(type(item) is not str or not 1 <= len(item) <= 256
                   or not re.fullmatch(r"[!-~]+", item) for item in items)
            or len(set(items)) != len(items)):
        raise DiscoveryError("AUTHORIZATION_CAPABILITY_INVALID")
    return value in items


def advertised_capabilities(metadata: dict[str, object],
                            endpoints: AuthorizationMetadata) -> AdvertisedCapabilities:
    if (type(metadata) is not dict or len(metadata) > _MAX_METADATA_BYTES or any(type(k) is not str for k in metadata)
            or type(endpoints) is not AuthorizationMetadata):
        raise DiscoveryError("AUTHORIZATION_CAPABILITY_INVALID")
    bounded_json_wire_size(metadata)
    if (not all(hasattr(endpoints, name) for name in
                ("issuer", "authorization_endpoint", "token_endpoint", "registration_endpoint"))
            or any(type(v) is not str or not 1 <= len(v) <= 2048 for v in (endpoints.issuer, endpoints.authorization_endpoint, endpoints.token_endpoint))
            or (endpoints.registration_endpoint is not None and
                (type(endpoints.registration_endpoint) is not str or not 1 <= len(endpoints.registration_endpoint) <= 2048))):
        raise DiscoveryError("AUTHORIZATION_CAPABILITY_INVALID")
    urls = (endpoints.authorization_endpoint, endpoints.token_endpoint)
    if endpoints.registration_endpoint is not None:
        urls += (endpoints.registration_endpoint,)
    if len(set(urls)) != len(urls):
        raise DiscoveryError("AUTHORIZATION_ENDPOINT_COLLISION")
    code_grant = _advertised(metadata, "grant_types_supported", "authorization_code")
    code_response = _advertised(metadata, "response_types_supported", "code")
    return AdvertisedCapabilities(
        authorization_code=code_grant and code_response,
        pkce_s256=_advertised(metadata, "code_challenge_methods_supported", "S256"),
        dynamic_registration=endpoints.registration_endpoint is not None,
        refresh_token=_advertised(metadata, "grant_types_supported", "refresh_token"),
        public_client=_advertised(metadata, "token_endpoint_auth_methods_supported", "none"),
    )


def require_utf8_media_type(value: object, allowed: tuple[str, ...]) -> str:
    """Bounded UTF-8 media subset; reject ambiguous or unsupported parameters."""
    if (type(allowed) is not tuple or not 1 <= len(allowed) <= 16
            or any(type(item) is not str or not 1 <= len(item) <= 128
                   or not re.fullmatch(r"[a-z0-9!#$&^_.+-]+/[a-z0-9!#$&^_.+-]+", item)
                   for item in allowed)
            or len(set(allowed)) != len(allowed)):
        raise DiscoveryError("MEDIA_TYPE_DENIED")
    if type(value) is not str or not value.isascii() or len(value) > 256:
        raise DiscoveryError("MEDIA_TYPE_DENIED")
    if any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise DiscoveryError("MEDIA_TYPE_DENIED")
    parts = value.split(";")
    media = parts[0].strip().lower()
    if media not in allowed or len(parts) > 2:
        raise DiscoveryError("MEDIA_TYPE_DENIED")
    if len(parts) == 2:
        key, sep, param = parts[1].partition("=")
        if (not sep or key.strip().lower() != "charset"
                or param.strip().lower() not in ('utf-8', '"utf-8"')):
            raise DiscoveryError("MEDIA_TYPE_DENIED")
    return media


class MetadataNotFound(DiscoveryError):
    """Explicit absent metadata, eligible for next discovery URL."""


def fetch_metadata(url: str, provider: RemoteProvider) -> dict[str, object]:
    """Only unauthenticated HTTPS GET, no credentials, redirects or proxy."""
    parts = urlsplit(require_provider_url(url, provider))
    if not (re.fullmatch(r"/\.well-known/(?:oauth-protected-resource|oauth-authorization-server|openid-configuration)(?:/[A-Za-z0-9._~/-]+)?", parts.path)
            or re.fullmatch(r"/[A-Za-z0-9._~/-]+/\.well-known/openid-configuration", parts.path)):
        raise DiscoveryError("METADATA_PATH_DENIED")
    connection = http.client.HTTPSConnection(provider.host, timeout=8)
    try:
        connection.request("GET", parts.path, headers={
            "Accept": "application/json", "Accept-Encoding": "identity",
            "User-Agent": "MST-remote-mcp-discovery/1",
        })
        response = connection.getresponse()
        if type(response.status) is not int:
            raise DiscoveryError("METADATA_HTTP_DENIED")
        if response.status in (404, 410):
            raise MetadataNotFound("METADATA_NOT_FOUND")
        if response.status != 200:
            raise DiscoveryError("METADATA_HTTP_DENIED")
        headers = response.getheaders()
        if (type(headers) is not list or len(headers) > 100
                or any(type(row) is not tuple or len(row) != 2
                       or any(type(v) is not str for v in row) for row in headers)):
            raise DiscoveryError("METADATA_CONTENT_DENIED")
        if any(not re.fullmatch(r"[A-Za-z0-9!#$%&'*+.^_`|~-]{1,64}", name)
               for name, _ in headers):
            raise DiscoveryError("METADATA_CONTENT_DENIED")
        if any(len(value) > 4096 or not re.fullmatch(r"[\t -~]*", value)
               for _, value in headers):
            raise DiscoveryError("METADATA_CONTENT_DENIED")
        if sum(len(name) + len(value) for name, value in headers) > 65536:
            raise DiscoveryError("METADATA_CONTENT_DENIED")
        for key in ("content-type", "content-encoding", "content-length", "transfer-encoding"):
            if sum(name.lower() == key for name, _ in headers) > 1:
                raise DiscoveryError("METADATA_CONTENT_DENIED")
        try:
            require_utf8_media_type(response.getheader("Content-Type", ""), ("application/json",))
        except DiscoveryError:
            raise DiscoveryError("METADATA_CONTENT_DENIED") from None
        encoding = response.getheader("Content-Encoding", "identity")
        if type(encoding) is not str or encoding != "identity":
            raise DiscoveryError("METADATA_CONTENT_DENIED")
        length = response.getheader("Content-Length", None)
        transfer = response.getheader("Transfer-Encoding", None)
        if transfer is not None and (type(transfer) is not str or transfer.lower() != "chunked" or length is not None):
            raise DiscoveryError("METADATA_CONTENT_DENIED")
        expected = None
        if length is not None:
            if type(length) is not str or not re.fullmatch(r"[0-9]{1,6}", length):
                raise DiscoveryError("METADATA_CONTENT_DENIED")
            expected = int(length)
            if not 0 < expected <= _MAX_METADATA_BYTES:
                raise DiscoveryError("METADATA_SIZE_DENIED")
        body = response.read(_MAX_METADATA_BYTES + 1)
        if type(body) is not bytes:
            raise DiscoveryError("METADATA_SIZE_DENIED")
        if expected is not None and len(body) != expected:
            raise DiscoveryError("METADATA_CONTENT_DENIED")
        return decode_metadata(body)
    except (OSError, http.client.HTTPException):
        raise DiscoveryError("METADATA_TRANSPORT_UNAVAILABLE") from None
    finally:
        connection.close()


MetadataReader = Callable[[str, RemoteProvider], dict[str, object]]


class _ReaderIssuerMismatch(DiscoveryError):
    """Fixed category for a non-exact issuer before detaching reader data."""


def _first_metadata(urls: tuple[str, ...], provider: RemoteProvider,
                    reader: MetadataReader, *, issuer_diagnostic: bool = False) -> dict[str, object]:
    if (type(urls) is not tuple or not 1 <= len(urls) <= 3
            or any(type(url) is not str or not 1 <= len(url) <= 2048 for url in urls)
            or len(set(urls)) != len(urls)):
        raise DiscoveryError("URL_DENIED")
    if not callable(reader):
        raise DiscoveryError("METADATA_OBJECT_REQUIRED")
    for url in urls:
        require_provider_url(url, provider)
    for url in urls:
        try:
            obj = reader(url, provider)
        except MetadataNotFound:
            continue
        if (type(obj) is not dict or len(obj) > _MAX_METADATA_BYTES
                or any(type(key) is not str for key in obj)):
            raise DiscoveryError("METADATA_OBJECT_REQUIRED")
        if issuer_diagnostic and type(obj.get("issuer")) is not str:
            raise _ReaderIssuerMismatch("ISSUER_IDENTITY_MISMATCH")
        bounded_json_wire_size(obj)
        return decode_metadata(json.dumps(obj, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("ascii"))
    raise DiscoveryError("METADATA_NOT_FOUND")


def discover_provider(name: str, reader: MetadataReader = fetch_metadata) -> dict[str, object]:
    """Emit only fixed statuses and flags, never remote bodies, URLs or tokens."""
    report: dict[str, object] = {
        "provider": name if type(name) is str and name in _PROVIDERS else "UNKNOWN",
        "status": "HOLD", "authenticated": False, "live_market_data_read": False,
        "retention_authorized": False, "cache_publication_authorized": False,
        "trading_authorized": False,
    }
    try:
        p = discovery_provider(name)
        resource = _first_metadata(resource_metadata_urls(p), p, reader)
        issuer = resource_issuer(resource, p)
        try:
            metadata = _first_metadata(issuer_metadata_urls(issuer, p), p, reader, issuer_diagnostic=True)
        except _ReaderIssuerMismatch:
            report["issuer_mismatch_category"] = "OTHER_OR_MISSING"
            raise
        candidate = metadata.get("issuer")
        if type(candidate) is not str or candidate != issuer:
            if type(candidate) is str and len(candidate) <= 2048 and candidate.rstrip("/") == issuer.rstrip("/"):
                report["issuer_mismatch_category"] = "TRAILING_SLASH_VARIANT"
            else:
                report["issuer_mismatch_category"] = "OTHER_OR_MISSING"
        endpoints = authorization_metadata(metadata, issuer, p)
        caps = advertised_capabilities(metadata, endpoints)
    except DiscoveryError as exc:
        # Only internally emitted fixed codes are exposed; injected errors are untrusted.
        allowed = {"PROVIDER_ENDPOINT_UNVERIFIED", "URL_DENIED", "METADATA_NOT_FOUND",
                   "METADATA_DUPLICATE_KEY", "METADATA_INVALID_JSON", "METADATA_SIZE_DENIED",
                   "METADATA_OBJECT_REQUIRED", "RESOURCE_IDENTITY_MISMATCH",
                   "ISSUER_SELECTION_UNVERIFIED", "AUTHORIZATION_METADATA_INCOMPLETE",
                   "ISSUER_IDENTITY_MISMATCH", "AUTHORIZATION_ENDPOINT_COLLISION",
                   "AUTHORIZATION_CAPABILITY_INVALID", "METADATA_PATH_DENIED",
                   "METADATA_HTTP_DENIED", "METADATA_CONTENT_DENIED", "METADATA_TRANSPORT_UNAVAILABLE"}
        code = str(exc)
        report["reason"] = code if code in allowed else "DISCOVERY_UNVERIFIED"
        return report
    report["status"] = "METADATA_ONLY_UNVERIFIED"
    report["advertised"] = vars(caps)
    return report


def main() -> None:
    print(json.dumps({"schema":"mst.remote_mcp.discovery.v1",
                      "providers":[discover_provider(n) for n in ("SSI","DNSE","VCBS")]},
                     sort_keys=True))


if __name__ == "__main__":
    main()

