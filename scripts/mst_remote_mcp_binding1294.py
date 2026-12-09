"""Detached offline session bindings; no hostile process, transport or authority claim."""
from __future__ import annotations

from scripts.mst_remote_mcp_http1219 import WireRequest
from scripts.mst_remote_mcp_runtime1189 import ToolInventory, ListedTool, ReviewedReadTool, ArgumentRule


class BindingDenied(ValueError):
    """Fixed, redacted diagnostic."""


def wire_snapshot(request: WireRequest) -> tuple:
    if (type(request) is not WireRequest or type(request.resource) is not str
            or not request.resource or len(request.resource) > 2048
            or type(request.body) is not bytes or not 0 < len(request.body) <= 65536
            or type(request.headers) is not tuple or len(request.headers) > 64):
        raise BindingDenied("BINDING_WIRE_DENIED")
    names = set()
    for row in request.headers:
        if (type(row) is not tuple or len(row) != 2
                or any(type(v) is not str for v in row) or not row[0]
                or row[0].lower() in names):
            raise BindingDenied("BINDING_WIRE_HEADERS_DENIED")
        names.add(row[0].lower())
    return request.resource, request.body, request.headers


