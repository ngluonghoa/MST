"""Detached offline session bindings; no hostile process, transport or authority claim."""
from __future__ import annotations

import re

from scripts.mst_remote_mcp_http1219 import WireRequest
from scripts.mst_remote_mcp_discovery1159 import remote_provider, DiscoveryError
from scripts.mst_remote_mcp_runtime1189 import ToolInventory, ListedTool, ReviewedReadTool, ArgumentRule, ReadCallIntent, require_inventory


class BindingDenied(ValueError):
    """Fixed, redacted diagnostic."""


def wire_snapshot(request: WireRequest) -> tuple:
    if (type(request) is not WireRequest
            or not {"resource", "body", "headers"} <= vars(request).keys()
            or type(request.resource) is not str
            or not request.resource or len(request.resource) > 2048
            or not request.resource.isascii()
            or any(ord(c) <= 32 or ord(c) == 127 for c in request.resource)
            or type(request.body) is not bytes or not 0 < len(request.body) <= 65536
            or type(request.headers) is not tuple or len(request.headers) > 64):
        raise BindingDenied("BINDING_WIRE_DENIED")
    names = set()
    remaining = 65536
    for row in request.headers:
        if (type(row) is not tuple or len(row) != 2
                or any(type(v) is not str for v in row)
                or not re.fullmatch(r"[A-Za-z0-9!#$%&\x27*+.^_`|~-]{1,64}", row[0])
                or len(row[1]) > 4096 or not re.fullmatch(r"[ -~]*", row[1])
                or row[0].lower() in names):
            raise BindingDenied("BINDING_WIRE_HEADERS_DENIED")
        names.add(row[0].lower())
        remaining -= len(row[0]) + len(row[1])
        if remaining < 0:
            raise BindingDenied("BINDING_WIRE_HEADERS_DENIED")
    return request.resource, request.body, request.headers


def inventory_snapshot(inventory: ToolInventory) -> tuple:
    try:
        require_inventory(inventory)
    except (ValueError, TypeError, AttributeError):
        raise BindingDenied("BINDING_INVENTORY_DENIED") from None
    if (type(inventory) is not ToolInventory or type(inventory.tools) is not tuple
            or len(inventory.tools) > 250 or type(inventory.cursors) is not tuple
            or any(type(c) is not str for c in inventory.cursors)
            or len(inventory.cursors) > 5 or type(inventory.pages) is not int
            or not 0 <= inventory.pages <= 5 or type(inventory.complete) is not bool):
        raise BindingDenied("BINDING_INVENTORY_DENIED")
    rows = []
    for tool in inventory.tools:
        if (type(tool) is not ListedTool or type(tool.name) is not str
                or type(tool.schema_sha256) is not str):
            raise BindingDenied("BINDING_INVENTORY_TOOL_DENIED")
        rows.append((tool.name, tool.schema_sha256))
    if len({r[0] for r in rows}) != len(rows):
        raise BindingDenied("BINDING_INVENTORY_TOOL_DENIED")
    return tuple(rows), inventory.cursors, inventory.pages, inventory.complete


def tool_snapshot(tool: ReviewedReadTool) -> tuple[str, str, str]:
    if (type(tool) is not ReviewedReadTool
            or not {"provider", "name", "schema_sha256"} <= vars(tool).keys()
            or any(type(v) is not str for v in (tool.provider, tool.name, tool.schema_sha256))):
        raise BindingDenied("BINDING_TOOL_DENIED")
    try:
        checked = ReviewedReadTool(tool.provider, tool.name, tool.schema_sha256)
    except (ValueError, TypeError, AttributeError):
        raise BindingDenied("BINDING_TOOL_DENIED") from None
    return checked.provider, checked.name, checked.schema_sha256


def rules_snapshot(rules: tuple[ArgumentRule, ...]) -> tuple:
    if type(rules) is not tuple or len(rules) > 16:
        raise BindingDenied("BINDING_RULES_DENIED")
    rows = []
    for rule in rules:
        if (type(rule) is not ArgumentRule
                or not {"name", "kind", "allowed"} <= vars(rule).keys()
                or type(rule.name) is not str
                or type(rule.kind) is not str or type(rule.allowed) is not tuple):
            raise BindingDenied("BINDING_RULES_DENIED")
        try:
            checked = ArgumentRule(rule.name, rule.kind, rule.allowed)
        except (ValueError, TypeError, AttributeError):
            raise BindingDenied("BINDING_RULES_DENIED") from None
        rows.append((checked.name, checked.kind, checked.allowed))
    if len({r[0] for r in rows}) != len(rows):
        raise BindingDenied("BINDING_RULES_DENIED")
    return tuple(rows)



def read_wire_snapshot(request: ReadCallIntent) -> tuple:
    if (type(request) is not ReadCallIntent
            or not {"provider", "resource", "request_id", "body", "headers"} <= vars(request).keys()
            or type(request.provider) is not str
            or not request.provider or type(request.request_id) is not int
            or not 1 <= request.request_id <= 2**31 - 1):
        raise BindingDenied("BINDING_READ_WIRE_DENIED")
    try:
        if type(request.resource) is not str or request.resource != remote_provider(request.provider).resource:
            raise BindingDenied("BINDING_READ_WIRE_DENIED")
    except DiscoveryError:
        raise BindingDenied("BINDING_READ_WIRE_DENIED") from None
    return (request.provider, request.request_id,
            wire_snapshot(WireRequest(request.resource, request.body, request.headers)))
