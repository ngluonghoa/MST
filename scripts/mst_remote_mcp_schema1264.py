"""Bounded offline schema/review conformance; no provider authority or transport."""
from __future__ import annotations

from hashlib import sha256
import re

from scripts.mst_remote_mcp_runtime1189 import (
    ArgumentRule, decode_message, encode_message, rpc_result, tools_page,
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
