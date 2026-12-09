"""Bounded offline advertised output conformance, not source attestation."""
from __future__ import annotations

from hashlib import sha256
import math

from scripts.mst_remote_mcp_runtime1189 import encode_message, decode_message, rpc_result, tools_page


class OutputDenied(ValueError):
    """Fixed diagnostic without remote content."""


def output_rows(body: bytes, request_id: int) -> tuple[tuple[str, bytes | None], ...]:
    listed, _ = tools_page(body, request_id)
    tools = rpc_result(body, request_id)["tools"]
    rows = []
    for tool, raw in zip(listed, tools):
        if "outputSchema" not in raw:
            rows.append((tool.name, None))
            continue
        schema = raw["outputSchema"]
        if not isinstance(schema, dict) or schema.get("type") != "object":
            raise OutputDenied("OUTPUT_ROOT_DENIED")
        rows.append((tool.name, encode_message(schema)))
    return tuple(rows)

def load_output(body: bytes, digest: str) -> dict:
    if not isinstance(body, bytes) or sha256(body).hexdigest() != digest:
        raise OutputDenied("OUTPUT_IDENTITY_DENIED")
    obj = decode_message(body)
    if obj.get("type") != "object" or encode_message(obj) != body:
        raise OutputDenied("OUTPUT_ROOT_DENIED")
    return obj

_COMMON = frozenset({"type", "title", "description", "enum"})
_KEYS = {
    "object": _COMMON | {"properties", "required", "additionalProperties"},
    "array": _COMMON | {"items", "minItems", "maxItems"},
    "string": _COMMON | {"minLength", "maxLength"},
    "integer": _COMMON | {"minimum", "maximum"},
    "number": _COMMON | {"minimum", "maximum"},
    "boolean": _COMMON,
    "null": _COMMON,
}


def output_kind(schema: dict) -> str:
    if not isinstance(schema, dict):
        raise OutputDenied("OUTPUT_NODE_DENIED")
    kind = schema.get("type")
    if not isinstance(kind, str) or kind not in _KEYS or not set(schema) <= _KEYS[kind]:
        raise OutputDenied("OUTPUT_VOCABULARY_DENIED")
    for key in ("title", "description"):
        if key in schema and (not isinstance(schema[key], str) or len(schema[key]) > 4096):
            raise OutputDenied("OUTPUT_ANNOTATION_DENIED")
    return kind


def scalar_matches(kind: str, value: object) -> bool:
    if kind == "number":
        return type(value) is int or (type(value) is float and math.isfinite(value))
    return type(value) is {"string": str, "integer": int, "boolean": bool, "null": type(None)}.get(kind)
