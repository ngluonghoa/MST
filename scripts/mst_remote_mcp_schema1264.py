"""Bounded offline schema/review conformance; no provider authority or transport."""
from __future__ import annotations

from hashlib import sha256
import re
from scripts.mst_remote_mcp_discovery1159 import bounded_json_wire_size, DiscoveryError

from scripts.mst_remote_mcp_runtime1189 import (
    ArgumentRule, decode_message, encode_message, rpc_result, tools_page, require_argument_rules,
)


class SchemaDenied(ValueError):
    """Fixed diagnostic; never echo provider schema or caller values."""


def schema_rows(body: bytes, request_id: int) -> tuple[tuple[str, bytes], ...]:
    """Retain canonical input schema bytes matched to the existing exact inventory."""
    listed, _ = tools_page(body, request_id)
    tools = rpc_result(body, request_id)["tools"]
    rows = tuple((tool.name, encode_message(raw["inputSchema"]))
                 for tool, raw in zip(listed, tools))
    if len(rows) != len(listed) or any(sha256(b).hexdigest() != tool.schema_sha256
                                      for (_, b), tool in zip(rows, listed)):
        raise SchemaDenied("SCHEMA_PAGE_DRIFT")
    return rows

_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,63}")
_ROOT = frozenset({"type", "properties", "required", "additionalProperties", "title", "description"})


def _annotations(obj: dict) -> None:
    for key in ("title", "description"):
        if key in obj:
            if type(obj[key]) is not str or len(obj[key]) > 4096:
                raise SchemaDenied("SCHEMA_ANNOTATION_DENIED")
            try:
                if len(obj[key].encode("utf-8")) > 4096:
                    raise SchemaDenied("SCHEMA_ANNOTATION_DENIED")
            except UnicodeError:
                raise SchemaDenied("SCHEMA_ANNOTATION_DENIED") from None


def load_reviewed_schema(body: bytes, expected_sha256: str) -> dict:
    if (type(body) is not bytes or not 0 < len(body) <= 65536
            or type(expected_sha256) is not str
            or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256)
            or sha256(body).hexdigest() != expected_sha256):
        raise SchemaDenied("SCHEMA_IDENTITY_DENIED")
    obj = decode_message(body)
    if (encode_message(obj) != body or obj.get("type") != "object"
            or not set(obj) <= _ROOT):
        raise SchemaDenied("SCHEMA_ROOT_DENIED")
    _annotations(obj)
    props = obj.get("properties", {})
    if (not isinstance(props, dict) or len(props) > 100
            or any(not isinstance(k, str) or not _NAME.fullmatch(k) for k in props)):
        raise SchemaDenied("SCHEMA_PROPERTIES_DENIED")
    return obj

def require_required(schema: dict, rules: tuple[ArgumentRule, ...]) -> None:
    try:
        require_argument_rules(rules)
    except ValueError:
        raise SchemaDenied("SCHEMA_RULES_DENIED") from None
    if type(schema) is not dict or len(schema) > 65536 or any(type(k) is not str for k in schema):
        raise SchemaDenied("SCHEMA_REQUIRED_DENIED")
    try:
        bounded_json_wire_size(schema)
    except DiscoveryError:
        raise SchemaDenied("SCHEMA_REQUIRED_DENIED") from None
    required = schema.get("required", [])
    if (type(required) is not list or len(required) > 100
            or any(type(k) is not str or not _NAME.fullmatch(k) for k in required)
            or len(set(required)) != len(required)
            or not set(required) <= {r.name for r in rules}):
        raise SchemaDenied("SCHEMA_REQUIRED_DENIED")

def _require_property_policy(schema: dict, rules: tuple[ArgumentRule, ...]) -> None:
    try:
        require_argument_rules(rules)
    except (ValueError, TypeError, AttributeError):
        raise SchemaDenied("SCHEMA_RULES_DENIED") from None
    if type(schema) is not dict or len(schema) > 65536 or any(type(k) is not str for k in schema):
        raise SchemaDenied("SCHEMA_ADDITIONAL_PROPERTIES_DENIED")
    extra = schema.get("additionalProperties", True)
    props = schema.get("properties", {})
    if (type(props) is not dict or len(props) > 100
            or any(type(k) is not str or not _NAME.fullmatch(k) for k in props)):
        raise SchemaDenied("SCHEMA_ADDITIONAL_PROPERTIES_DENIED")
    if type(extra) is not bool or (not extra and any(r.name not in props for r in rules)):
        raise SchemaDenied("SCHEMA_ADDITIONAL_PROPERTIES_DENIED")

def _require_schema_wire(schema: dict, reason: str = "SCHEMA_ADDITIONAL_PROPERTIES_DENIED") -> None:
    try:
        bounded_json_wire_size(schema)
    except DiscoveryError:
        raise SchemaDenied(reason) from None


def require_property_policy(schema: dict, rules: tuple[ArgumentRule, ...]) -> None:
    _require_property_policy(schema, rules)
    _require_schema_wire(schema)

_COMMON = frozenset({"type", "enum", "title", "description"})
_STRING = _COMMON | {"minLength", "maxLength"}
_INTEGER = _COMMON | {"minimum", "maximum"}


def _require_property_types(schema: dict, rules: tuple[ArgumentRule, ...]) -> None:
    _require_property_policy(schema, rules)
    props = schema.get("properties", {})
    for prop in props.values():
        if type(prop) is not dict or len(prop) > 6 or any(type(k) is not str for k in prop):
            raise SchemaDenied("SCHEMA_PROPERTY_TYPE_DENIED")
        kind = prop.get("type")
        if type(kind) is not str:
            raise SchemaDenied("SCHEMA_PROPERTY_TYPE_DENIED")
        allowed = _STRING if kind == "string" else _INTEGER if kind == "integer" else ()
        if not allowed or not set(prop) <= allowed:
            raise SchemaDenied("SCHEMA_PROPERTY_TYPE_DENIED")
        _annotations(prop)
    for rule in rules:
        if rule.name in props and rule.kind != props[rule.name]["type"]:
            raise SchemaDenied("SCHEMA_RULE_TYPE_DENIED")

def require_property_types(schema: dict, rules: tuple[ArgumentRule, ...]) -> None:
    _require_property_types(schema, rules)
    _require_schema_wire(schema)


def require_string_bounds(schema: dict, rules: tuple[ArgumentRule, ...]) -> None:
    _require_property_types(schema, rules)
    by_name = {r.name: r for r in rules}
    for name, prop in schema.get("properties", {}).items():
        if prop["type"] != "string":
            continue
        low = prop.get("minLength", 0)
        high = prop.get("maxLength")
        if (type(low) is not int or low < 0
                or ("maxLength" in prop and (type(high) is not int or high < low))):
            raise SchemaDenied("SCHEMA_STRING_BOUND_DENIED")
        if name in by_name and any(len(v) < low or (high is not None and len(v) > high)
                                   for v in by_name[name].allowed):
            raise SchemaDenied("SCHEMA_STRING_VALUE_DENIED")
    _require_schema_wire(schema)

def require_integer_bounds(schema: dict, rules: tuple[ArgumentRule, ...]) -> None:
    _require_property_types(schema, rules)
    by_name = {r.name: r for r in rules}
    for name, prop in schema.get("properties", {}).items():
        if prop["type"] != "integer":
            continue
        low, high = prop.get("minimum"), prop.get("maximum")
        if (("minimum" in prop and type(low) is not int)
                or ("maximum" in prop and type(high) is not int)
                or (low is not None and high is not None and low > high)):
            raise SchemaDenied("SCHEMA_INTEGER_BOUND_DENIED")
        if name in by_name and any((low is not None and v < low) or
                                   (high is not None and v > high)
                                   for v in by_name[name].allowed):
            raise SchemaDenied("SCHEMA_INTEGER_VALUE_DENIED")
    _require_schema_wire(schema)

def require_enum_values(schema: dict, rules: tuple[ArgumentRule, ...]) -> None:
    _require_property_types(schema, rules)
    by_name = {r.name: r for r in rules}
    for name, prop in schema.get("properties", {}).items():
        if "enum" not in prop:
            continue
        values = prop["enum"]
        typ = str if prop["type"] == "string" else int
        if (type(values) is not list or not 1 <= len(values) <= 100
                or any(type(v) is not typ for v in values)):
            raise SchemaDenied("SCHEMA_ENUM_DENIED")
    # Preserve typed enum diagnostics before bounding the complete wire; hash only after the bound.
    _require_schema_wire(schema)
    for name, prop in schema.get("properties", {}).items():
        if "enum" not in prop:
            continue
        values = prop["enum"]
        if len(set(values)) != len(values):
            raise SchemaDenied("SCHEMA_ENUM_DENIED")
        if name in by_name and any(v not in values for v in by_name[name].allowed):
            raise SchemaDenied("SCHEMA_ENUM_VALUE_DENIED")

def require_schema_rules(body: bytes, digest: str, rules: tuple[ArgumentRule, ...]) -> None:
    """Prove all allowed caller arguments satisfy this bounded advertised subset."""
    obj = load_reviewed_schema(body, digest)
    require_required(obj, rules)
    require_property_policy(obj, rules)
    require_property_types(obj, rules)
    require_string_bounds(obj, rules)
    require_integer_bounds(obj, rules)
    require_enum_values(obj, rules)
