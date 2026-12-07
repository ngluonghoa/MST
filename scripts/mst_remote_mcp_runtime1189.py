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

