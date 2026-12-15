"""Offline MCP legacy JSON-RPC intent and validation, no network or persistence."""
from __future__ import annotations
from dataclasses import dataclass, field
import hashlib
import json
import math
import re
from scripts.mst_remote_mcp_discovery1159 import decode_metadata, DiscoveryError, bounded_json_wire_size


class RuntimeDenied(ValueError):
    """Fixed non-sensitive diagnostic."""


def _require_json_keys(value: object, depth: int = 0, budget: list[int] | None = None) -> None:
    if budget is None:
        budget = [65536, 65536]
    def consume_text(text: str) -> None:
        if len(text) > budget[1]:
            raise ValueError
        budget[1] -= len(text.encode("utf-8"))
        if budget[1] < 0:
            raise ValueError
    budget[0] -= 1
    if depth > 64 or budget[0] < 0:
        raise ValueError
    if type(value) is dict:
        for key, child in value.items():
            if type(key) is not str:
                raise ValueError
            consume_text(key)
            _require_json_keys(child, depth + 1, budget)
    elif type(value) in (list, tuple):
        for child in value:
            _require_json_keys(child, depth + 1, budget)
    elif type(value) is str:
        consume_text(value)
    elif type(value) is int:
        # Upper bound on decimal digits without converting untrusted integers.
        digits = max(1, (value.bit_length() * 30103 + 99999) // 100000)
        budget[1] -= digits + int(value < 0)
        if budget[1] < 0:
            raise ValueError
    elif type(value) is float and not math.isfinite(value):
        raise ValueError
    elif value is not None and type(value) not in (bool, int, float):
        raise ValueError


def encode_message(obj: dict[str, object]) -> bytes:
    try:
        if type(obj) is not dict:
            raise ValueError
        _require_json_keys(obj)
    except (ValueError,TypeError,RecursionError):
        raise RuntimeDenied("MESSAGE_INVALID") from None
    try:
        bounded_json_wire_size(obj, allow_tuples=True)
    except DiscoveryError as exc:
        code = "MESSAGE_SIZE_DENIED" if str(exc) == "METADATA_SIZE_DENIED" else "MESSAGE_INVALID"
        raise RuntimeDenied(code) from None
    try:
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
    if type(method) is not str or len(method) != 10 or method not in _METHODS or type(params) is not dict:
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
    if type(version) is not str or len(version) != 10 or version not in _LEGACY_VERSIONS:
        raise RuntimeDenied("PROTOCOL_VERSION_UNVERIFIED")
    return rpc_request(request_id,"initialize",{"protocolVersion":version,"capabilities":{},
        "clientInfo":{"name":"MST","version":"1"}})


@dataclass(frozen=True)
class LegacyCapabilities:
    version: str
    tools_supported: bool
    list_changed: bool


def initialize_result(body: bytes, request_id: int, expected_version: str) -> LegacyCapabilities:
    if type(expected_version) is not str or len(expected_version) != 10 or expected_version not in _LEGACY_VERSIONS:
        raise RuntimeDenied("PROTOCOL_VERSION_UNVERIFIED")
    obj=rpc_result(body,request_id)
    if obj.get("protocolVersion")!=expected_version:
        raise RuntimeDenied("PROTOCOL_VERSION_MISMATCH")
    caps=obj.get("capabilities")
    server=obj.get("serverInfo")
    if not isinstance(caps,dict) or not isinstance(server,dict) or any(not isinstance(server.get(k),str) or not server[k] for k in ("name","version")):
        raise RuntimeDenied("INITIALIZE_INVALID")
    tools=caps.get("tools")
    if "tools" in caps and (type(tools) is not dict or type(tools.get("listChanged",False)) is not bool):
        raise RuntimeDenied("INITIALIZE_INVALID")
    return LegacyCapabilities(expected_version,isinstance(tools,dict),bool(tools.get("listChanged",False)) if isinstance(tools,dict) else False)

_SESSION=re.compile(r"[!-~]{1,256}")


@dataclass(frozen=True)
class LegacySession:
    capabilities: LegacyCapabilities
    session_id: str | None=field(repr=False,default=None)

    def __post_init__(self):
        if (type(self.capabilities) is not LegacyCapabilities
                or type(self.capabilities.version) is not str
                or len(self.capabilities.version) != 10
                or self.capabilities.version not in _LEGACY_VERSIONS
                or type(self.capabilities.tools_supported) is not bool
                or type(self.capabilities.list_changed) is not bool
                or (self.capabilities.list_changed and not self.capabilities.tools_supported)):
            raise RuntimeDenied("SESSION_INVALID")
        if self.session_id is not None and (type(self.session_id) is not str or not _SESSION.fullmatch(self.session_id)):
            raise RuntimeDenied("SESSION_ID_DENIED")


def require_legacy_session(session: LegacySession) -> LegacySession:
    if type(session) is not LegacySession or not {"capabilities", "session_id"} <= vars(session).keys():
        raise RuntimeDenied("SESSION_INVALID")
    try:
        LegacySession.__post_init__(session)
    except (ValueError, TypeError, AttributeError):
        raise RuntimeDenied("SESSION_INVALID") from None
    return session


def initialized_notification(session: LegacySession) -> bytes:
    require_legacy_session(session)
    return encode_message({"jsonrpc":"2.0","method":"notifications/initialized"})


def legacy_headers(session: LegacySession) -> dict[str,str]:
    require_legacy_session(session)
    headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream",
             "MCP-Protocol-Version":session.capabilities.version}
    if session.session_id is not None:
        headers["Mcp-Session-Id"]=session.session_id
    return headers

_TOOL_NAME=re.compile(r"[A-Za-z0-9_.-]{1,128}")


@dataclass(frozen=True)
class ListedTool:
    name: str
    schema_sha256: str


def tools_page(body: bytes, request_id: int) -> tuple[tuple[ListedTool,...],str|None]:
    obj=rpc_result(body,request_id)
    tools=obj.get("tools")
    if not isinstance(tools,list) or len(tools)>100:
        raise RuntimeDenied("TOOLS_PAGE_INVALID")
    seen=set()
    result=[]
    for t in tools:
        if not isinstance(t,dict) or not isinstance(t.get("name"),str) or not _TOOL_NAME.fullmatch(t["name"]) or t["name"] in seen:
            raise RuntimeDenied("TOOL_IDENTITY_INVALID")
        schema=t.get("inputSchema")
        if not isinstance(schema,dict) or schema.get("type")!="object":
            raise RuntimeDenied("TOOL_SCHEMA_INVALID")
        seen.add(t["name"])
        result.append(ListedTool(t["name"],hashlib.sha256(encode_message(schema)).hexdigest()))
    cursor=obj.get("nextCursor")
    if cursor is not None and (not isinstance(cursor,str) or not re.fullmatch(r"[!-~]{1,512}",cursor)):
        raise RuntimeDenied("TOOLS_CURSOR_INVALID")
    return tuple(result),cursor


@dataclass(frozen=True)
class ToolInventory:
    tools: tuple[ListedTool,...]=()
    cursors: tuple[str,...]=field(repr=False,default=())
    pages: int=0
    complete: bool=False


def require_inventory(inventory: ToolInventory) -> ToolInventory:
    if (type(inventory) is not ToolInventory
            or not {"tools", "cursors", "pages", "complete"} <= vars(inventory).keys()
            or type(inventory.tools) is not tuple
            or len(inventory.tools) > 250 or type(inventory.cursors) is not tuple
            or len(inventory.cursors) > 5 or type(inventory.pages) is not int
            or not 0 <= inventory.pages <= 5 or type(inventory.complete) is not bool):
        raise RuntimeDenied("INVENTORY_STATE_INVALID")
    if (any(type(c) is not str or not re.fullmatch(r"[!-~]{1,512}", c)
            for c in inventory.cursors)
            or len(set(inventory.cursors)) != len(inventory.cursors)
            or len(inventory.cursors) != inventory.pages - int(inventory.complete)
            or len(inventory.tools) > inventory.pages * 100
            or (inventory.pages == 5 and not inventory.complete)):
        raise RuntimeDenied("INVENTORY_STATE_INVALID")
    for t in inventory.tools:
        if (type(t) is not ListedTool or type(getattr(t, "name", None)) is not str
                or not _TOOL_NAME.fullmatch(t.name)
                or type(getattr(t, "schema_sha256", None)) is not str
                or not re.fullmatch(r"[0-9a-f]{64}", t.schema_sha256)):
            raise RuntimeDenied("INVENTORY_TOOL_INVALID")
    if len({t.name for t in inventory.tools}) != len(inventory.tools):
        raise RuntimeDenied("INVENTORY_TOOL_INVALID")
    return inventory


def append_page(inventory: ToolInventory, body: bytes, request_id: int,
                sent_cursor: str|None=None) -> ToolInventory:
    require_inventory(inventory)
    if inventory.complete or inventory.pages>=5:
        raise RuntimeDenied("INVENTORY_PAGE_LIMIT")
    expected=inventory.cursors[-1] if inventory.cursors else None
    if (sent_cursor is not None and type(sent_cursor) is not str) or sent_cursor != expected:
        raise RuntimeDenied("INVENTORY_CURSOR_MISMATCH")
    tools,cursor=tools_page(body,request_id)
    names={t.name for t in inventory.tools}
    if any(t.name in names for t in tools) or len(inventory.tools)+len(tools)>250:
        raise RuntimeDenied("INVENTORY_TOOL_LIMIT_OR_DUPLICATE")
    if cursor is not None and cursor in inventory.cursors:
        raise RuntimeDenied("INVENTORY_CURSOR_CYCLE")
    if cursor is not None and inventory.pages == 4:
        raise RuntimeDenied("INVENTORY_PAGE_LIMIT")
    return ToolInventory(inventory.tools+tools,inventory.cursors+((cursor,) if cursor else ()),inventory.pages+1,cursor is None)


def list_request(session: LegacySession, request_id: int, inventory: ToolInventory) -> bytes:
    require_legacy_session(session)
    require_inventory(inventory)
    if (not session.capabilities.tools_supported or session.capabilities.list_changed
            or inventory.complete or inventory.pages>=5):
        raise RuntimeDenied("INVENTORY_UNAVAILABLE")
    return rpc_request(request_id,"tools/list",{"cursor":inventory.cursors[-1]} if inventory.cursors else {})


from scripts.mst_remote_mcp_discovery1159 import remote_provider

@dataclass(frozen=True)
class ReviewedReadTool:
    """Caller-reviewed offline contract, not proof of provider authorization."""
    provider: str
    name: str
    schema_sha256: str

    def __post_init__(self):
        remote_provider(self.provider)
        if type(self.name) is not str or not _TOOL_NAME.fullmatch(self.name) or type(self.schema_sha256) is not str or not re.fullmatch(r"[0-9a-f]{64}",self.schema_sha256):
            raise RuntimeDenied("REVIEWED_TOOL_INVALID")


def require_reviewed_tool(review: ReviewedReadTool, provider: str, inventory: ToolInventory) -> None:
    require_inventory(inventory)
    if type(review) is not ReviewedReadTool:
        raise RuntimeDenied("REVIEWED_TOOL_INVALID")
    try:
        ReviewedReadTool.__post_init__(review)
    except AttributeError:
        raise RuntimeDenied("REVIEWED_TOOL_INVALID") from None
    if type(provider) is not str or review.provider != provider or not inventory.complete:
        raise RuntimeDenied("TOOL_REVIEW_UNVERIFIED")
    matches=[t for t in inventory.tools if t.name==review.name]
    if len(matches)!=1 or matches[0].schema_sha256!=review.schema_sha256:
        raise RuntimeDenied("TOOL_SCHEMA_DRIFT")


_ARG=re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,63}")

@dataclass(frozen=True)
class ArgumentRule:
    name: str
    kind: str
    allowed: tuple[str|int,...]

    def __post_init__(self):
        if (type(self.name) is not str or not _ARG.fullmatch(self.name)
                or type(self.kind) is not str or self.kind not in ("string","integer")
                or type(self.allowed) is not tuple or not 1<=len(self.allowed)<=100):
            raise RuntimeDenied("ARGUMENT_RULE_INVALID")
        typ=str if self.kind=="string" else int
        if any(type(v) is not typ or (isinstance(v,str) and (not v.isascii() or not 1<=len(v)<=128 or any(ord(c)<32 or ord(c)==127 for c in v))) for v in self.allowed):
            raise RuntimeDenied("ARGUMENT_RULE_INVALID")
        if typ is int and any(abs(v) > 2**53-1 for v in self.allowed):
            raise RuntimeDenied("ARGUMENT_RULE_INVALID")
        if len(set(self.allowed)) != len(self.allowed):
            raise RuntimeDenied("ARGUMENT_RULE_INVALID")


def require_argument_rules(rules: tuple[ArgumentRule,...]) -> None:
    if type(rules) is not tuple or len(rules)>16 or any(type(r) is not ArgumentRule for r in rules):
        raise RuntimeDenied("ARGUMENTS_DENIED")
    for rule in rules:
        try:
            ArgumentRule.__post_init__(rule)
        except (ValueError, TypeError, AttributeError):
            raise RuntimeDenied("ARGUMENTS_DENIED") from None
    if len({r.name for r in rules})!=len(rules):
        raise RuntimeDenied("ARGUMENTS_DENIED")


def validate_arguments(rules: tuple[ArgumentRule,...], args: dict[str,object]) -> dict[str,object]:
    require_argument_rules(rules)
    if (type(args) is not dict or len(args) != len(rules)
            or any(type(k) is not str or not _ARG.fullmatch(k) for k in args)):
        raise RuntimeDenied("ARGUMENTS_DENIED")
    names={r.name for r in rules}
    if set(args)!=names:
        raise RuntimeDenied("ARGUMENTS_DENIED")
    result={}
    for rule in rules:
        v=args[rule.name]
        typ=str if rule.kind=="string" else int
        if (type(v) is not typ
                or (typ is str and not 1 <= len(v) <= 128)
                or (typ is int and not -(2**53 - 1) <= v <= 2**53 - 1)
                or v not in rule.allowed):
            raise RuntimeDenied("ARGUMENTS_DENIED")
        result[rule.name]=v
    return result


from datetime import datetime
from scripts.mst_remote_mcp_token1179 import TokenLease,bearer_value,require_token_lease

@dataclass(frozen=True)
class ReadCallIntent:
    provider: str
    resource: str
    request_id: int
    body: bytes=field(repr=False)
    headers: tuple[tuple[str,str],...]=field(repr=False)


def prepare_read_call(lease: TokenLease, session: LegacySession, review: ReviewedReadTool,
                      inventory: ToolInventory, rules: tuple[ArgumentRule,...],
                      args: dict[str,object], request_id: int, now: datetime) -> ReadCallIntent:
    require_legacy_session(session)
    require_token_lease(lease)
    c=lease.policy.client
    if not session.capabilities.tools_supported or session.capabilities.list_changed:
        # No asynchronous invalidation support in this subset.
        raise RuntimeDenied("TOOL_INVENTORY_MUTABILITY_UNVERIFIED")
    require_reviewed_tool(review,c.provider,inventory)
    body=rpc_request(request_id,"tools/call",{"name":review.name,"arguments":validate_arguments(rules,args)})
    headers=legacy_headers(session)
    headers["Authorization"]=bearer_value(lease,c,c.resource,now)
    return ReadCallIntent(c.provider,c.resource,request_id,body,tuple(sorted(headers.items())))


def read_result(intent: ReadCallIntent, body: bytes) -> tuple[dict[str,object],dict[str,object]]:
    """Caller-supplied response; no source semantics or transport authenticity proof."""
    if (type(intent) is not ReadCallIntent or type(getattr(intent, "provider", None)) is not str
            or type(getattr(intent, "resource", None)) is not str
            or type(getattr(intent, "body", None)) is not bytes
            or len(intent.body) > 65536 or type(getattr(intent, "headers", None)) is not tuple
            or not hasattr(intent, "request_id")):
        raise RuntimeDenied("READ_INTENT_REQUIRED")
    if type(intent.request_id) is not int or not 1 <= intent.request_id <= 2**31-1:
        raise RuntimeDenied("REQUEST_ID_DENIED")
    if (len(intent.headers) > 64 or any(type(row) is not tuple or len(row) != 2
            or any(type(v) is not str for v in row) for row in intent.headers)):
        raise RuntimeDenied("READ_INTENT_REQUIRED")
    if any(len(value) > 4096 or not re.fullmatch(r"[ -~]*", value)
           for _, value in intent.headers):
        raise RuntimeDenied("READ_INTENT_REQUIRED")
    if any(not re.fullmatch(r"[A-Za-z0-9!#$%&\x27*+.^_`|~-]{1,64}", name)
           for name, _ in intent.headers):
        raise RuntimeDenied("READ_INTENT_REQUIRED")
    names = [name.lower() for name, _ in intent.headers]
    if len(set(names)) != len(names):
        raise RuntimeDenied("READ_INTENT_REQUIRED")
    if sum(len(name) + len(value) for name, value in intent.headers) > 65536:
        raise RuntimeDenied("READ_INTENT_REQUIRED")
    try:
        if remote_provider(intent.provider).resource != intent.resource:
            raise RuntimeDenied("READ_INTENT_REQUIRED")
    except DiscoveryError:
        raise RuntimeDenied("READ_INTENT_REQUIRED") from None
    obj=rpc_result(body,intent.request_id)
    if not set(obj) <= {"structuredContent", "content", "isError", "_meta"}:
        raise RuntimeDenied("TOOL_RESULT_DENIED")
    if (("content" in obj and type(obj["content"]) is not list)
            or ("_meta" in obj and type(obj["_meta"]) is not dict)):
        raise RuntimeDenied("TOOL_RESULT_DENIED")
    error=obj.get("isError",False)
    if type(error) is not bool or error:
        raise RuntimeDenied("TOOL_RESULT_DENIED")
    data=obj.get("structuredContent")
    if not isinstance(data,dict):
        raise RuntimeDenied("STRUCTURED_RESULT_REQUIRED")
    try:
        bounded_json_wire_size(obj)
    except DiscoveryError:
        raise RuntimeDenied("TOOL_RESULT_DENIED") from None
    digest=hashlib.sha256(encode_message(data)).hexdigest()
    return data,{"provider":intent.provider,"status":"CALLER_RESPONSE_UNVERIFIED",
        "structured_sha256":digest,"transport_verified":False,"source_qualified":False,
        "retention_authorized":False,"cache_publication_authorized":False,"trading_authorized":False}

