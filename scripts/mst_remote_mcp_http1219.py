"""Bounded legacy MCP HTTP response and request-binding candidate.

No network dispatch, credentials storage, actual provider rights or SSE reconnect.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import re
from threading import Lock

from scripts.mst_remote_mcp_discovery1159 import remote_provider
from scripts.mst_remote_mcp_runtime1189 import (
    LegacySession, ToolInventory, initialize_request, initialize_result,
    initialized_notification, legacy_headers, list_request, append_page, rpc_result,
)
from scripts.mst_remote_mcp_token1179 import TokenLease, bearer_value


class HttpDenied(ValueError):
    """Fixed, redacted diagnostic."""


@dataclass(frozen=True)
class ResponseEnvelope:
    status: int
    headers: tuple[tuple[str,str], ...] = field(repr=False)
    body: bytes = field(repr=False)

    def __post_init__(self):
        if (type(self.status) is not int or not 100 <= self.status <= 599
                or not isinstance(self.headers,tuple) or len(self.headers)>64
                or not isinstance(self.body,bytes) or len(self.body)>65536):
            raise HttpDenied("HTTP_ENVELOPE_DENIED")
        for pair in self.headers:
            if (not isinstance(pair,tuple) or len(pair)!=2
                    or not isinstance(pair[0],str) or not re.fullmatch(r"[A-Za-z0-9!#$%&'*+.^_`|~-]{1,64}",pair[0])
                    or not isinstance(pair[1],str) or len(pair[1])>4096
                    or not re.fullmatch(r"[ -~]*",pair[1])):
                raise HttpDenied("HTTP_HEADER_DENIED")
