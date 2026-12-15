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
