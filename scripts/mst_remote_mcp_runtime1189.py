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

_METHODS=frozenset({"initialize","tools/list","tools/call"})


def rpc_request(request_id: int, method: str, params: dict[str,object]) -> bytes:
    if type(request_id) is not int or not 1 <= request_id <= 2**31-1:
        raise RuntimeDenied("REQUEST_ID_DENIED")
    if not isinstance(method,str) or method not in _METHODS or not isinstance(params,dict):
        raise RuntimeDenied("METHOD_DENIED")
    return encode_message({"jsonrpc":"2.0","id":request_id,"method":method,"params":params})


def rpc_result(body: bytes, request_id: int) -> dict[str,object]:
    if type(request_id) is not int or not 1 <= request_id <= 2**31-1:
        raise RuntimeDenied("REQUEST_ID_DENIED")
    obj=decode_message(body)
    if obj.get("jsonrpc")!="2.0" or type(obj.get("id")) is not int or obj["id"]!=request_id:
        raise RuntimeDenied("RESPONSE_ID_MISMATCH")
    if "error" in obj:
        if set(obj)!={"jsonrpc","id","error"}:
            raise RuntimeDenied("RESPONSE_INVALID")
        raise RuntimeDenied("REMOTE_RPC_ERROR")
    result=obj.get("result")
    if set(obj)!={"jsonrpc","id","result"} or not isinstance(result,dict):
        raise RuntimeDenied("RESPONSE_INVALID")
    return result

_LEGACY_VERSIONS=frozenset({"2025-03-26","2025-06-18","2025-11-25"})


def initialize_request(request_id: int, version: str) -> bytes:
    if not isinstance(version,str) or version not in _LEGACY_VERSIONS:
        raise RuntimeDenied("PROTOCOL_VERSION_UNVERIFIED")
    return rpc_request(request_id,"initialize",{"protocolVersion":version,"capabilities":{},
        "clientInfo":{"name":"MST","version":"1"}})


@dataclass(frozen=True)
class LegacyCapabilities:
    version: str
    tools_supported: bool
    list_changed: bool


def initialize_result(body: bytes, request_id: int, expected_version: str) -> LegacyCapabilities:
    if not isinstance(expected_version,str) or expected_version not in _LEGACY_VERSIONS:
        raise RuntimeDenied("PROTOCOL_VERSION_UNVERIFIED")
    obj=rpc_result(body,request_id)
    if obj.get("protocolVersion")!=expected_version:
        raise RuntimeDenied("PROTOCOL_VERSION_MISMATCH")
    caps=obj.get("capabilities")
    server=obj.get("serverInfo")
    if not isinstance(caps,dict) or not isinstance(server,dict) or any(not isinstance(server.get(k),str) or not server[k] for k in ("name","version")):
        raise RuntimeDenied("INITIALIZE_INVALID")
    tools=caps.get("tools")
    if tools is not None and (not isinstance(tools,dict) or type(tools.get("listChanged",False)) is not bool):
        raise RuntimeDenied("INITIALIZE_INVALID")
    return LegacyCapabilities(expected_version,isinstance(tools,dict),bool(tools.get("listChanged",False)) if isinstance(tools,dict) else False)

_SESSION=re.compile(r"[!-~]{1,256}")


@dataclass(frozen=True)
class LegacySession:
    capabilities: LegacyCapabilities
    session_id: str | None=field(repr=False,default=None)

    def __post_init__(self):
        if (not isinstance(self.capabilities,LegacyCapabilities)
                or self.capabilities.version not in _LEGACY_VERSIONS
                or type(self.capabilities.tools_supported) is not bool
                or type(self.capabilities.list_changed) is not bool):
            raise RuntimeDenied("SESSION_INVALID")
        if self.session_id is not None and (not isinstance(self.session_id,str) or not _SESSION.fullmatch(self.session_id)):
            raise RuntimeDenied("SESSION_ID_DENIED")


def initialized_notification(session: LegacySession) -> bytes:
    if not isinstance(session,LegacySession):
        raise RuntimeDenied("SESSION_INVALID")
    return encode_message({"jsonrpc":"2.0","method":"notifications/initialized"})


def legacy_headers(session: LegacySession) -> dict[str,str]:
    headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream",
             "MCP-Protocol-Version":session.capabilities.version}
    if session.session_id is not None:
        headers["Mcp-Session-Id"]=session.session_id
    return headers

