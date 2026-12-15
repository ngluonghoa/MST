"""Bounded offline advertised output conformance, not source attestation."""
from __future__ import annotations

from hashlib import sha256
import json
import math
import re

from scripts.mst_remote_mcp_runtime1189 import encode_message, decode_message, rpc_result, tools_page
from scripts.mst_remote_mcp_discovery1159 import bounded_json_wire_size, DiscoveryError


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
    if (type(body) is not bytes or not 0 < len(body) <= 65536
            or type(digest) is not str
            or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or sha256(body).hexdigest() != digest):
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
    if type(schema) is not dict or len(schema) > 7 or any(type(k) is not str for k in schema):
        raise OutputDenied("OUTPUT_NODE_DENIED")
    kind = schema.get("type")
    if type(kind) is not str or kind not in _KEYS or not set(schema) <= _KEYS[kind]:
        raise OutputDenied("OUTPUT_VOCABULARY_DENIED")
    for key in ("title", "description"):
        if key in schema:
            if type(schema[key]) is not str or len(schema[key]) > 4096:
                raise OutputDenied("OUTPUT_ANNOTATION_DENIED")
            try:
                if len(schema[key].encode("utf-8")) > 4096:
                    raise OutputDenied("OUTPUT_ANNOTATION_DENIED")
            except UnicodeError:
                raise OutputDenied("OUTPUT_ANNOTATION_DENIED") from None
    return kind


def scalar_matches(kind: str, value: object) -> bool:
    if type(kind) is not str:
        return False
    if kind == "string":
        if type(value) is not str or len(value) > 65536:
            return False
        try:
            return len(value.encode("utf-8")) <= 65536
        except UnicodeError:
            return False
    if kind in ("number", "integer") and type(value) is int:
        # Keep direct numeric values within the reviewed JSON integer magnitude.
        return value.bit_length() <= 14280
    if kind == "number":
        return type(value) is float and math.isfinite(value)
    return type(value) is {"string": str, "boolean": bool, "null": type(None)}.get(kind)

def _bounds(schema: dict, lo: str, hi: str, kind: str) -> tuple:
    low, high = schema.get(lo), schema.get(hi)
    for key, value in ((lo, low), (hi, high)):
        if key in schema and (not scalar_matches(kind, value) or
                              (kind == "integer" and lo in ("minLength", "minItems") and value < 0)):
            raise OutputDenied("OUTPUT_BOUND_DENIED")
    if low is not None and high is not None and low > high:
        raise OutputDenied("OUTPUT_BOUND_DENIED")
    return low, high


def _enum(schema: dict, kind: str) -> list | None:
    if "enum" not in schema:
        return None
    values = schema["enum"]
    if (kind in ("object", "array") or type(values) is not list or not 1 <= len(values) <= 100
            or any(not scalar_matches(kind, v) for v in values)):
        raise OutputDenied("OUTPUT_ENUM_DENIED")
    if kind == "string" and sum(len(v.encode("utf-8")) for v in values) > 65536:
        raise OutputDenied("OUTPUT_ENUM_DENIED")
    if kind in ("integer", "number") and sum(
            max(1, (v.bit_length() * 30103 + 99999) // 100000) + int(v < 0)
            if type(v) is int else 32 for v in values) > 65536:
        raise OutputDenied("OUTPUT_ENUM_DENIED")
    # Preserve the reviewed direct enum text limit, including its exact boundary.
    if kind == "string":
        if sum(len(json.dumps(v, ensure_ascii=True)) - 2 for v in values) > 65536:
            raise OutputDenied("OUTPUT_ENUM_DENIED")
    else:
        try:
            bounded_json_wire_size(values)
        except DiscoveryError:
            raise OutputDenied("OUTPUT_ENUM_DENIED") from None
    if len(set(values)) != len(values):
        raise OutputDenied("OUTPUT_ENUM_DENIED")
    return values


def scalar_constraints(schema: dict, value: object) -> None:
    kind = output_kind(schema)
    if not scalar_matches(kind, value):
        raise OutputDenied("OUTPUT_SCALAR_DENIED")
    if kind in ("string", "number", "integer"):
        low, high = (_bounds(schema, "minLength", "maxLength", "integer") if kind == "string"
                     else _bounds(schema, "minimum", "maximum", kind))
        actual = len(value) if kind == "string" else value
        if (low is not None and actual < low) or (high is not None and actual > high):
            raise OutputDenied("OUTPUT_VALUE_BOUND_DENIED")
    values = _enum(schema, kind)
    if values is not None and value not in values:
        raise OutputDenied("OUTPUT_ENUM_VALUE_DENIED")
    # Bare string-enum helpers retain the §1518 text-boundary contract.
    if kind != "string" or set(schema) != {"type", "enum"}:
        _wire_schema_budget(schema)

def _valid_field(value: object) -> bool:
    if type(value) is not str or not 1 <= len(value) <= 128:
        return False
    try:
        return len(value.encode("utf-8")) <= 128
    except UnicodeError:
        return False


def _object_shape(schema: dict) -> tuple[dict, list, bool]:
    props, required, extra = schema.get("properties", {}), schema.get("required", []), schema.get("additionalProperties", True)
    if (type(props) is not dict or len(props) > 100
            or any(not _valid_field(k) for k in props)
            or type(required) is not list or len(required) > 100
            or any(not _valid_field(k) for k in required)
            or len(set(required)) != len(required) or type(extra) is not bool
            or (not extra and not set(required) <= set(props))):
        raise OutputDenied("OUTPUT_OBJECT_SHAPE_DENIED")
    return props, required, extra


def object_children(schema: dict, value: object) -> tuple:
    if (output_kind(schema) != "object" or type(value) is not dict or len(value) > 100
            or any(not _valid_field(k) for k in value)):
        raise OutputDenied("OUTPUT_OBJECT_DENIED")
    _enum(schema, "object")
    props, required, extra = _object_shape(schema)
    if not set(required) <= set(value) or (not extra and not set(value) <= set(props)):
        raise OutputDenied("OUTPUT_OBJECT_FIELDS_DENIED")
    for child in props.values():
        output_kind(child)
    _payload_budget(value)
    _wire_payload_budget(value)
    _wire_schema_budget(schema)
    return tuple((props[k], v) for k, v in value.items() if k in props)

def _array_shape(schema: dict) -> tuple:
    item = schema.get("items")
    if type(item) is not dict or len(item) > 7 or any(type(k) is not str for k in item):
        raise OutputDenied("OUTPUT_ITEMS_DENIED")
    low, high = _bounds(schema, "minItems", "maxItems", "integer")
    return item, low, high


def array_children(schema: dict, value: object) -> tuple:
    if output_kind(schema) != "array" or type(value) is not list or len(value) > 250:
        raise OutputDenied("OUTPUT_ARRAY_DENIED")
    _enum(schema, "array")
    item, low, high = _array_shape(schema)
    output_kind(item)
    if (low is not None and len(value) < low) or (high is not None and len(value) > high):
        raise OutputDenied("OUTPUT_ARRAY_SIZE_DENIED")
    _payload_budget(value)
    _wire_payload_budget(value)
    _wire_schema_budget(schema)
    return tuple((item, v) for v in value)

def prepare_output(body: bytes, digest: str) -> dict:
    root = load_output(body, digest)
    stack = [(root, 0)]
    count = 0
    while stack:
        schema, depth = stack.pop()
        count += 1
        if depth > 8 or count > 512:
            raise OutputDenied("OUTPUT_SCHEMA_BUDGET_DENIED")
        kind = output_kind(schema)
        _enum(schema, kind)
        if kind == "object":
            props, _, _ = _object_shape(schema)
            stack.extend((p, depth + 1) for p in props.values())
        elif kind == "array":
            item, _, _ = _array_shape(schema)
            stack.append((item, depth + 1))
        elif kind == "string":
            _bounds(schema, "minLength", "maxLength", "integer")
        elif kind in ("integer", "number"):
            _bounds(schema, "minimum", "maximum", kind)
    return root

def _payload_budget(value: object) -> None:
    stack = [(value, 0)]
    count = 0
    text_budget = 65536
    while stack:
        node, depth = stack.pop()
        count += 1
        if count > 4096 or depth > 8:
            raise OutputDenied("OUTPUT_PAYLOAD_BUDGET_DENIED")
        if type(node) is dict:
            if len(node) > 100 or any(not isinstance(k, str) or (type(k) is str and len(k) > 128) for k in node):
                raise OutputDenied("OUTPUT_PAYLOAD_OBJECT_DENIED")
            try:
                for key in node:
                    if type(key) is not str:
                        raise ValueError
                    key_size = len(key.encode("utf-8"))
                    text_budget -= key_size
                    if key_size > 128 or text_budget < 0:
                        raise ValueError
            except (ValueError, UnicodeError):
                raise OutputDenied("OUTPUT_PAYLOAD_WIRE_DENIED") from None
            stack.extend((v, depth + 1) for v in node.values())
        elif type(node) is list:
            if len(node) > 250:
                raise OutputDenied("OUTPUT_PAYLOAD_ARRAY_DENIED")
            stack.extend((v, depth + 1) for v in node)
        elif not any(scalar_matches(k, node) for k in ("string", "number", "boolean", "null")):
            raise OutputDenied("OUTPUT_PAYLOAD_SCALAR_DENIED")
        elif type(node) is str:
            text_budget -= len(node.encode("utf-8"))
            if text_budget < 0:
                raise OutputDenied("OUTPUT_PAYLOAD_WIRE_DENIED")
        elif type(node) is int:
            digits = max(1, (node.bit_length() * 30103 + 99999) // 100000)
            text_budget -= digits + int(node < 0)
            if text_budget < 0:
                raise OutputDenied("OUTPUT_PAYLOAD_WIRE_DENIED")



def _wire_schema_budget(schema: object) -> None:
    try:
        bounded_json_wire_size(schema)
    except DiscoveryError:
        raise OutputDenied("OUTPUT_SCHEMA_BUDGET_DENIED") from None


def _wire_payload_budget(value: object) -> None:
    # The legacy text/node budget is distinct from serialized wire size.
    try:
        bounded_json_wire_size(value)
    except DiscoveryError:
        raise OutputDenied("OUTPUT_PAYLOAD_WIRE_DENIED") from None


def validate_output(body: bytes, digest: str, value: dict) -> None:
    root = prepare_output(body, digest)
    _payload_budget(value)
    # Direct callers have not necessarily passed through the bounded JSON decoder.
    # Enforce the same Unicode and wire-size boundaries as parsed results.
    try:
        decode_message(encode_message(value))
    except (ValueError, TypeError, UnicodeError, RecursionError):
        raise OutputDenied("OUTPUT_PAYLOAD_WIRE_DENIED") from None
    stack = [(root, value)]
    while stack:
        schema, node = stack.pop()
        kind = output_kind(schema)
        if kind == "object":
            stack.extend(object_children(schema, node))
        elif kind == "array":
            stack.extend(array_children(schema, node))
        else:
            scalar_constraints(schema, node)
