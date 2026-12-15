"""P2 read-only restoration of §240/§242 private UNPUBLISHED candidates.
B01/B02/B03/F02/F04: separate pinned identity from live authorization.
Caller must supply an independently authorized private Drive session and
explicit per-partition read permission. No write, publish, highwater or trade.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import md5, sha256
import json
import re
from datetime import date

from scripts import mst_private_chunk_readback240 as c
from scripts import mst_private_unpublished_manifest242 as m
from scripts.mst_ssi_retrieval_provenance import SSI_PROVENANCE_SCHEMA, validate_provenance
from scripts.mst_mfx_ssi_readonly import _native_source_row, MAX_ROWS


class RestoreDenied(ValueError):
    """Fixed messages; private IDs and raw provider data are never logged."""


@dataclass(frozen=True)
class ManifestPin:
    file_id: str = field(repr=False)
    sha256: str = field(repr=False)
    provider: str
    symbol: str
    native_tf: str
    source_run: str = field(repr=False)

    def __post_init__(self):
        if (type(self.file_id) is not str or not c.DRIVE_ID.fullmatch(self.file_id)
                or type(self.sha256) is not str or not c.HEX_SHA.fullmatch(self.sha256)
                or self.provider not in c.PROVIDERS or self.symbol not in c.SYMBOLS
                or self.native_tf not in c.TFS or type(self.source_run) is not str
                or not c.RUN_ID.fullmatch(self.source_run)):
            raise RestoreDenied("invalid private manifest pin")

    @property
    def scope(self):
        return (self.provider, self.symbol, self.native_tf)

    @property
    def name(self):
        return "_".join((m.DIGEST_TAG, *self.scope, self.source_run, self.sha256)) + ".json"


@dataclass(frozen=True)
class ChunkReference:
    file_id: str = field(repr=False)
    sha256: str = field(repr=False)
    bytes_verified: int
    provider: str
    symbol: str
    native_tf: str

    def __post_init__(self):
        if (type(self.file_id) is not str or not c.DRIVE_ID.fullmatch(self.file_id)
                or type(self.sha256) is not str or not c.HEX_SHA.fullmatch(self.sha256)
                or type(self.bytes_verified) is not int or not 20 <= self.bytes_verified <= c.MAX_BYTES
                or type(self.provider) is not str or self.provider not in c.PROVIDERS
                or type(self.symbol) is not str or self.symbol not in c.SYMBOLS
                or type(self.native_tf) is not str or self.native_tf not in c.TFS):
            raise RestoreDenied("invalid private chunk reference")


def _decode(raw, limit):
    if type(raw) is not bytes or not 20 <= len(raw) <= limit:
        raise RestoreDenied("private candidate byte bounds")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=c._no_duplicate_keys,
                           parse_constant=c._deny_constant)
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError):
        raise RestoreDenied("invalid private candidate JSON") from None
    if type(value) is not dict:
        raise RestoreDenied("private candidate object required")
    return value


def restore_manifest_bytes(raw, pin):
    """Resolve a separately pinned manifest into its exact source chunk reference."""
    if type(pin) is not ManifestPin or type(raw) is not bytes or sha256(raw).hexdigest() != pin.sha256:
        raise RestoreDenied("manifest pin mismatch")
    v = _decode(raw, m.MAX_MANIFEST_BYTES)
    try:
        ref = ChunkReference(c._id(v["source_chunk_file_id"]), v["source_chunk_sha256"],
                             v["source_chunk_byte_count"], *pin.scope)
        if (type(ref.sha256) is not str or not c.HEX_SHA.fullmatch(ref.sha256)
                or type(ref.bytes_verified) is not int or not 20 <= ref.bytes_verified <= c.MAX_BYTES
                or ref.file_id == pin.file_id
                or raw != m._build_manifest(ref, pin.source_run)):
            raise RestoreDenied("manifest source contract mismatch")
    except (KeyError, ValueError, TypeError, OverflowError):
        raise RestoreDenied("manifest source contract mismatch") from None
    return ref

def _authorize(pin, authorize, confirm):
    if type(pin) is not ManifestPin or confirm != "READ_UNPUBLISHED_CACHE_ONLY":
        raise RestoreDenied("explicit private cache restore required")
    try:
        allowed = authorize(pin.scope)
    except Exception:
        raise RestoreDenied("private cache read authorization unavailable") from None
    if allowed is not True:
        raise RestoreDenied("private cache read denied")


def _private_meta(session, file_id, parent, name, limit):
    info = c._get_json(session, c.FILES + "/" + file_id, params={
        "fields": "id,name,mimeType,parents,trashed,shared,ownedByMe,isAppAuthorized,size,md5Checksum,version,appProperties",
    })
    size, version = info.get("size"), info.get("version")
    if (info.get("id") != file_id or info.get("name") != name
            or info.get("parents") != [parent] or info.get("mimeType") != c.MIME
            or info.get("trashed") is not False or info.get("shared") is not False
            or info.get("ownedByMe") is not True or info.get("isAppAuthorized") is not True
            or type(size) is not str or not re.fullmatch(r"[1-9][0-9]{0,7}", size)
            or not 20 <= int(size) <= limit or type(version) is not str
            or not re.fullmatch(r"[1-9][0-9]{0,19}", version)):
        raise RestoreDenied("private cache metadata denied")
    return info


def _read_media(session, file_id, parent, name, digest, limit):
    before = _private_meta(session, file_id, parent, name, limit)
    if [x["id"] for x in c._list_exact(session, parent, name)] != [file_id]:
        raise RestoreDenied("private cache identity not unique")
    try:
        response = session.get(c.FILES + "/" + file_id, params={"alt": "media"},
                               timeout=35, allow_redirects=False)
        raw = response.content
        if (response.status_code != 200 or type(raw) is not bytes
                or len(raw) != int(before["size"]) or sha256(raw).hexdigest() != digest
                or md5(raw, usedforsecurity=False).hexdigest() != before.get("md5Checksum")):
            raise RestoreDenied("private cache media pin mismatch")
    except Exception:
        raise RestoreDenied("private cache media read failed") from None
    if before != _private_meta(session, file_id, parent, name, limit):
        raise RestoreDenied("private cache version changed")
    c._get_media(session, file_id, raw, digest)
    if (before != _private_meta(session, file_id, parent, name, limit)
            or [x["id"] for x in c._list_exact(session, parent, name)] != [file_id]):
        raise RestoreDenied("private cache identity changed")
    return raw, before


def read_pinned_manifest(session, pin, *, chunks_id, manifests_id, authorize, confirm):
    _authorize(pin, authorize, confirm)
    chunks_id, manifests_id = c._id(chunks_id), c._id(manifests_id)
    m._private_sibling_folders(session, chunks_id, manifests_id)
    raw, meta = _read_media(session, pin.file_id, manifests_id, pin.name,
                            pin.sha256, m.MAX_MANIFEST_BYTES)
    ref = restore_manifest_bytes(raw, pin)
    if meta.get("appProperties") != m._manifest_props(ref, pin.source_run, pin.sha256):
        raise RestoreDenied("private manifest properties mismatch")
    return raw, ref

def restore_chunk_bytes(raw, ref):
    """Inspect original envelope; do not infer issuer closure, adjusted basis or rights."""
    if (type(ref) is not ChunkReference or type(raw) is not bytes
            or len(raw) != ref.bytes_verified or sha256(raw).hexdigest() != ref.sha256):
        raise RestoreDenied("source chunk pin mismatch")
    v = _decode(raw, c.MAX_BYTES)
    base = {"schema", "project", "provider", "symbol", "native_tf", "raw_native", "eligible_for_signals"}
    version = v.get("schema")
    if (v.get("project") != "MST" or (v.get("provider"), v.get("symbol"), v.get("native_tf"))
            != (ref.provider, ref.symbol, ref.native_tf) or v.get("eligible_for_signals") is not False
            or type(v.get("raw_native")) not in (dict, list) or not v["raw_native"]):
        raise RestoreDenied("source chunk scope mismatch")
    if version == c.SCHEMA and set(v) == base:
        return v
    if version != SSI_PROVENANCE_SCHEMA or ref.provider != "SSI" or set(v) != base | {"retrieval_provenance"}:
        raise RestoreDenied("source chunk schema unsupported")
    try:
        prov, rows = v["retrieval_provenance"], v["raw_native"]
        validate_provenance(prov, rows, {
            "MST_SSI_FROM_DATE": prov["requested_from_date"],
            "MST_SSI_TO_DATE": prov["requested_to_date"],
            "MST_SOURCE_SYMBOL": ref.symbol, "MST_SOURCE_TF": ref.native_tf,
        })
        first, last = date.fromisoformat(prov["requested_from_date"]), date.fromisoformat(prov["requested_to_date"])
        if len(rows) > MAX_ROWS:
            raise ValueError
        labels = set()
        for row in rows:
            if type(row) is not dict or set(row) != {"symbol","tradingDate","open","high","low","close","volume"}:
                raise ValueError
            label = _native_source_row(row, symbol=ref.symbol, first=first, last=last, timeframe=ref.native_tf)
            if label in labels:
                raise ValueError
            labels.add(label)
    except (ValueError, KeyError, TypeError, OverflowError):
        raise RestoreDenied("source chunk provenance invalid") from None
    return v

def read_pinned_chunk(session, pin, ref, *, chunks_id, manifests_id, authorize, confirm):
    _authorize(pin, authorize, confirm)
    if (type(ref) is not ChunkReference
            or (ref.provider, ref.symbol, ref.native_tf) != pin.scope):
        raise RestoreDenied("chunk restore partition mismatch")
    chunks_id, manifests_id = c._id(chunks_id), c._id(manifests_id)
    m._private_sibling_folders(session, chunks_id, manifests_id)
    name = c._candidate_name(*pin.scope, pin.source_run, ref.sha256)
    raw, meta = _read_media(session, c._id(ref.file_id), chunks_id, name, ref.sha256, c.MAX_BYTES)
    restore_chunk_bytes(raw, ref)
    if meta["version"] != c._file_metadata(session, ref.file_id, chunks_id, name, ref.sha256,
                                           raw, *pin.scope, pin.source_run):
        raise RestoreDenied("source chunk version changed after read")
    return raw

@dataclass(frozen=True)
class RestoredPartition:
    pin: ManifestPin
    manifest_bytes: bytes = field(repr=False)
    chunk_bytes: bytes = field(repr=False)
    manifest_version: str
    chunk_version: str

    def __post_init__(self):
        ref = restore_manifest_bytes(self.manifest_bytes, self.pin)
        restore_chunk_bytes(self.chunk_bytes, ref)
        if any(type(v) is not str or not re.fullmatch(r"[1-9][0-9]{0,19}", v)
               for v in (self.manifest_version, self.chunk_version)):
            raise RestoreDenied("private cache versions required")

    @property
    def scope(self):
        return self.pin.scope

    @property
    def signal_eligible(self):
        return False

    @property
    def cache_head_published(self):
        return False


def restore_partition(session, pin, *, chunks_id, manifests_id, authorize, confirm):
    kw = dict(chunks_id=chunks_id, manifests_id=manifests_id, authorize=authorize, confirm=confirm)
    manifest, ref = read_pinned_manifest(session, pin, **kw)
    raw = read_pinned_chunk(session, pin, ref, **kw)
    # Re-read both content-addressed entries after obtaining both payloads.
    _authorize(pin, authorize, confirm)
    m._private_sibling_folders(session, chunks_id, manifests_id)
    manifest2, ref2 = read_pinned_manifest(session, pin, **kw)
    if manifest2 != manifest or ref2 != ref:
        raise RestoreDenied("manifest changed during pair restore")
    name = c._candidate_name(*pin.scope, pin.source_run, ref.sha256)
    if [x["id"] for x in c._list_exact(session, chunks_id, name)] != [ref.file_id]:
        raise RestoreDenied("chunk identity changed during pair restore")
    cv = c._file_metadata(session, ref.file_id, chunks_id, name, ref.sha256, raw, *pin.scope, pin.source_run)
    mv = m._manifest_meta(session, pin.file_id, manifests_id, pin.name, manifest,
                          m._manifest_props(ref, pin.source_run, pin.sha256))
    return RestoredPartition(pin, manifest, raw, mv, cv)

@dataclass(frozen=True)
class RestoredCache:
    partitions: tuple[RestoredPartition, ...]

    def __post_init__(self):
        if (type(self.partitions) is not tuple or len(self.partitions) > 45
                or any(type(x) is not RestoredPartition for x in self.partitions)):
            raise RestoreDenied("private cache partition set invalid")
        scopes = [x.scope for x in self.partitions]
        if scopes != sorted(set(scopes)):
            raise RestoreDenied("private cache partition scope ambiguous")

    @property
    def bytes_restored(self):
        return sum(len(x.manifest_bytes) + len(x.chunk_bytes) for x in self.partitions)


def _pin_set(pins):
    if (type(pins) is not tuple or len(pins) > 45
            or any(type(pin) is not ManifestPin for pin in pins)):
        raise RestoreDenied("bounded private cache pin set required")
    by_scope = {pin.scope: pin for pin in pins}
    if len(by_scope) != len(pins) or len({p.file_id for p in pins}) != len(pins):
        raise RestoreDenied("duplicate private cache partition")
    return by_scope


def _budget(max_bytes, pin_count):
    if (type(max_bytes) is not int or not 0 <= max_bytes <= 45 * (c.MAX_BYTES + m.MAX_MANIFEST_BYTES)
            or pin_count * (c.MAX_BYTES + m.MAX_MANIFEST_BYTES) > max_bytes):
        raise RestoreDenied("private cache restore budget exceeded")


def restore_cache(session, pins, *, max_bytes, chunks_id, manifests_id, authorize, confirm):
    by_scope = _pin_set(pins)
    _budget(max_bytes, len(by_scope))
    for pin in by_scope.values():
        _authorize(pin, authorize, confirm)
    return RestoredCache(tuple(restore_partition(
        session, by_scope[scope], chunks_id=chunks_id, manifests_id=manifests_id,
        authorize=authorize, confirm=confirm) for scope in sorted(by_scope)))

@dataclass(frozen=True)
class RestoreDelta:
    unchanged: tuple[ManifestPin, ...]
    refresh: tuple[ManifestPin, ...]
    removed: tuple[tuple[str, str, str], ...]


def plan_restore_delta(prior, desired):
    if type(prior) is not RestoredCache:
        raise RestoreDenied("prior private cache snapshot required")
    old = _pin_set(tuple(x.pin for x in prior.partitions))
    new = _pin_set(desired)
    unchanged, refresh = [], []
    for scope, pin in sorted(new.items()):
        previous = old.get(scope)
        if previous == pin:
            unchanged.append(pin)
        else:
            if previous is not None and int(pin.source_run) <= int(previous.source_run):
                raise RestoreDenied("private cache source run rollback or conflict")
            refresh.append(pin)
    return RestoreDelta(tuple(unchanged), tuple(refresh), tuple(sorted(old.keys() - new.keys())))

def _reuse_partition(session, previous, *, chunks_id, manifests_id, authorize, confirm):
    pin = previous.pin
    _authorize(pin, authorize, confirm)
    m._private_sibling_folders(session, c._id(chunks_id), c._id(manifests_id))
    ref = restore_manifest_bytes(previous.manifest_bytes, pin)
    restore_chunk_bytes(previous.chunk_bytes, ref)
    name = c._candidate_name(*pin.scope, pin.source_run, ref.sha256)
    def versions():
        if ([x["id"] for x in c._list_exact(session, manifests_id, pin.name)] != [pin.file_id]
                or [x["id"] for x in c._list_exact(session, chunks_id, name)] != [ref.file_id]):
            raise RestoreDenied("private cache reuse identity missing")
        return (
            m._manifest_meta(session, pin.file_id, manifests_id, pin.name, previous.manifest_bytes,
                             m._manifest_props(ref, pin.source_run, pin.sha256)),
            c._file_metadata(session, ref.file_id, chunks_id, name, ref.sha256,
                             previous.chunk_bytes, *pin.scope, pin.source_run),
        )
    first = versions()
    _authorize(pin, authorize, confirm)
    if first != versions() or first != (previous.manifest_version, previous.chunk_version):
        return restore_partition(session, pin, chunks_id=chunks_id, manifests_id=manifests_id,
                                 authorize=authorize, confirm=confirm)
    # Reused bytes are independently pinned historical reference bytes, NOT
    # evidence of current remote media immutability or fresh source authority.
    return previous


def restore_incremental(session, prior, desired, *, max_bytes, chunks_id, manifests_id, authorize, confirm):
    delta = plan_restore_delta(prior, desired)
    pins = _pin_set(desired)
    _budget(max_bytes, len(pins))
    for pin in pins.values():
        _authorize(pin, authorize, confirm)
    old = {x.scope: x for x in prior.partitions}
    kw = dict(chunks_id=chunks_id, manifests_id=manifests_id, authorize=authorize, confirm=confirm)
    result = [_reuse_partition(session, old[p.scope], **kw) for p in delta.unchanged]
    result.extend(restore_partition(session, p, **kw) for p in delta.refresh)
    return RestoredCache(tuple(sorted(result, key=lambda x: x.scope)))

@dataclass(frozen=True)
class RecoveredReference:
    current_pin: ManifestPin
    historical: RestoredPartition

    def __post_init__(self):
        if (type(self.current_pin) is not ManifestPin or type(self.historical) is not RestoredPartition
                or self.current_pin.scope != self.historical.scope
                or int(self.historical.pin.source_run) >= int(self.current_pin.source_run)):
            raise RestoreDenied("recovery reference must be older same partition")

    @property
    def usable_as_current_head(self):
        return False


def recover_reference(session, current_pin, historical_pin, *, chunks_id, manifests_id, authorize, confirm):
    if (type(current_pin) is not ManifestPin or type(historical_pin) is not ManifestPin
            or current_pin.scope != historical_pin.scope
            or int(historical_pin.source_run) >= int(current_pin.source_run)):
        raise RestoreDenied("explicit older recovery pin required")
    recovered = restore_partition(session, historical_pin, chunks_id=chunks_id,
                                  manifests_id=manifests_id, authorize=authorize, confirm=confirm)
    return RecoveredReference(current_pin, recovered)

def read_restored_native(cache, pin, *, authorize, confirm):
    """Private reference consumer. Returns an isolated decoded copy, never canonical bars."""
    if type(cache) is not RestoredCache:
        raise RestoreDenied("private restored cache required")
    _authorize(pin, authorize, confirm)
    matches = [x for x in cache.partitions if x.scope == pin.scope]
    if len(matches) != 1 or matches[0].pin != pin:
        raise RestoreDenied("requested pinned cache partition unavailable")
    partition = matches[0]
    ref = restore_manifest_bytes(partition.manifest_bytes, pin)
    return restore_chunk_bytes(partition.chunk_bytes, ref)["raw_native"]


def private_cache_inventory(cache):
    """Redacted status for the operational UI: no source values, IDs or hashes."""
    if type(cache) is not RestoredCache:
        raise RestoreDenied("private restored cache required")
    return {
        "status": "UNPUBLISHED_REFERENCE_ONLY",
        "partition_count": len(cache.partitions),
        "native_timeframes": sorted({x.pin.native_tf for x in cache.partitions}),
        "cache_head_published": False, "qualified_source": False,
        "signal_eligible": False, "trade_orders": 0,
    }
