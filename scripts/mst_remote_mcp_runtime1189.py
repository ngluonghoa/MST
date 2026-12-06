"""Offline MCP legacy JSON-RPC intent and validation, no network or persistence."""
from __future__ import annotations
from dataclasses import dataclass, field
import hashlib
import json
import re
from scripts.mst_remote_mcp_discovery1159 import decode_metadata, DiscoveryError


class RuntimeDenied(ValueError):
    """Fixed non-sensitive diagnostic."""


def encode_message(obj: dict[str, object]) -> bytes:
    try:
        if not isinstance(obj,dict):
            raise ValueError
        body=json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")
    except (ValueError,TypeError,RecursionError):
        raise RuntimeDenied("MESSAGE_INVALID") from None
    if not 0 < len(body) <= 65536:
        raise RuntimeDenied("MESSAGE_SIZE_DENIED")
    return body


def decode_message(body: bytes) -> dict[str,object]:
    try:
        return decode_metadata(body)
    except DiscoveryError:
        raise RuntimeDenied("MESSAGE_INVALID") from None

