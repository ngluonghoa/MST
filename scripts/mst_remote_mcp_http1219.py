"""Bounded legacy MCP HTTP response and request-binding candidate.

No network dispatch, credentials storage, actual provider rights or SSE reconnect.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import re
from threading import Lock

from scripts.mst_remote_mcp_discovery1159 import remote_provider, require_utf8_media_type, DiscoveryError
from scripts.mst_remote_mcp_runtime1189 import (
    LegacySession, LegacyCapabilities, ToolInventory, ListedTool, initialize_request, initialize_result,
    initialized_notification, legacy_headers, list_request, append_page, rpc_result, require_legacy_session,
)
from scripts.mst_remote_mcp_token1179 import TokenLease, TokenPolicy, SecretTokens, bearer_value, require_token_lease
from scripts.mst_remote_mcp_oauth1169 import PublicClient
from scripts.mst_remote_mcp_pin1315 import offline_pin


class HttpDenied(ValueError):
    """Fixed, redacted diagnostic."""


@dataclass(frozen=True)
class ResponseEnvelope:
    status: int
    headers: tuple[tuple[str,str], ...] = field(repr=False)
    body: bytes = field(repr=False)

    def __post_init__(self):
        if (type(self.status) is not int or not 100 <= self.status <= 599
                or type(self.headers) is not tuple or len(self.headers)>64
                or type(self.body) is not bytes or len(self.body)>65536):
            raise HttpDenied("HTTP_ENVELOPE_DENIED")
        remaining = 65536
        for pair in self.headers:
            if (type(pair) is not tuple or len(pair)!=2
                    or type(pair[0]) is not str or not re.fullmatch(r"[A-Za-z0-9!#$%&'*+.^_`|~-]{1,64}",pair[0])
                    or type(pair[1]) is not str or len(pair[1])>4096
                    or not re.fullmatch(r"[ -~]*",pair[1])):
                raise HttpDenied("HTTP_HEADER_DENIED")
            remaining -= len(pair[0]) + len(pair[1])
            if remaining < 0:
                raise HttpDenied("HTTP_HEADER_DENIED")

def response_header(reply: ResponseEnvelope, name: str) -> str | None:
    # Caller-held response envelopes are validated at consumption, not just creation.
    if type(reply) is not ResponseEnvelope:
        raise HttpDenied("HTTP_ENVELOPE_DENIED")
    try:
        ResponseEnvelope.__post_init__(reply)
    except (ValueError, TypeError, AttributeError):
        raise HttpDenied("HTTP_ENVELOPE_DENIED") from None
    if type(name) is not str or not re.fullmatch(r"[A-Za-z0-9!#$%&'*+.^_`|~-]{1,64}", name):
        raise HttpDenied("HTTP_HEADER_NAME_DENIED")
    matches=[value for key,value in reply.headers if key.lower()==name.lower()]
    if len(matches)>1:
        raise HttpDenied("HTTP_HEADER_AMBIGUOUS")
    return matches[0] if matches else None


def validate_framing(reply: ResponseEnvelope) -> None:
    length=response_header(reply,"Content-Length")
    transfer=response_header(reply,"Transfer-Encoding")
    encoding=response_header(reply,"Content-Encoding")
    if encoding not in (None,"identity"):
        raise HttpDenied("HTTP_ENCODING_DENIED")
    if transfer is not None and (transfer.lower()!="chunked" or length is not None):
        raise HttpDenied("HTTP_FRAMING_DENIED")
    if length is not None and (not re.fullmatch(r"[0-9]{1,6}",length) or int(length)!=len(reply.body)):
        raise HttpDenied("HTTP_FRAMING_DENIED")

def response_media(reply: ResponseEnvelope) -> str:
    validate_framing(reply)
    if reply.status != 200:
        raise HttpDenied("HTTP_RPC_STATUS_DENIED")
    raw=response_header(reply,"Content-Type")
    try:
        return require_utf8_media_type(raw, ("application/json", "text/event-stream"))
    except DiscoveryError:
        raise HttpDenied("HTTP_RPC_MEDIA_DENIED") from None


def json_response(reply: ResponseEnvelope, request_id: int) -> bytes:
    if response_media(reply)!="application/json":
        raise HttpDenied("HTTP_JSON_REQUIRED")
    rpc_result(reply.body,request_id)
    return reply.body

def sse_response(reply: ResponseEnvelope, request_id: int) -> bytes:
    """Finite, closed body subset; no server requests, progress or resume."""
    if response_media(reply)!="text/event-stream":
        raise HttpDenied("HTTP_SSE_REQUIRED")
    try:
        text=reply.body.decode("utf-8").replace("\r\n","\n")
    except UnicodeError:
        raise HttpDenied("HTTP_SSE_DENIED") from None
    if "\r" in text or not text.endswith("\n\n"):
        raise HttpDenied("HTTP_SSE_DENIED")
    lines=text.split("\n")
    if len(lines)>256 or any(len(line)>32768 for line in lines):
        raise HttpDenied("HTTP_SSE_DENIED")
    result=None
    data=[]
    for line in lines:
        if not line:
            if data:
                if result is not None:
                    raise HttpDenied("HTTP_SSE_MULTIPLE_MESSAGES")
                result="\n".join(data).encode("utf-8")
                data=[]
        elif line.startswith(":"):
            continue
        elif line.startswith("data:"):
            value=line[5:]
            data.append(value[1:] if value.startswith(" ") else value)
        else:
            # No event IDs, retry, unknown events or server-initiated messages.
            raise HttpDenied("HTTP_SSE_FIELD_DENIED")
    if result is None:
        raise HttpDenied("HTTP_SSE_RESULT_REQUIRED")
    rpc_result(result,request_id)
    return result

def rpc_response(reply: ResponseEnvelope, request_id: int) -> bytes:
    if response_media(reply)=="application/json":
        return json_response(reply,request_id)
    return sse_response(reply,request_id)


def notification_response(reply: ResponseEnvelope) -> None:
    validate_framing(reply)
    if reply.status!=202 or reply.body:
        raise HttpDenied("HTTP_NOTIFICATION_DENIED")

@dataclass(frozen=True)
class WireRequest:
    resource: str
    body: bytes = field(repr=False)
    headers: tuple[tuple[str,str],...] = field(repr=False)


def _wire_matches(request: WireRequest, expected: WireRequest) -> bool:
    try:
        return (type(request) is WireRequest
                and offline_pin(request, (WireRequest,), allow_tuples=True)
                == offline_pin(expected, (WireRequest,), allow_tuples=True))
    except (ValueError, TypeError, AttributeError):
        return False


def _wire(lease: TokenLease, body: bytes, now: datetime, session: LegacySession | None=None) -> WireRequest:
    require_token_lease(lease)
    c=lease.policy.client
    provider=remote_provider(c.provider)
    if c.resource!=provider.resource:
        raise HttpDenied("HTTP_RESOURCE_DENIED")
    headers=legacy_headers(session) if session is not None else {
        "Content-Type":"application/json","Accept":"application/json, text/event-stream"}
    headers["Authorization"]=bearer_value(lease,c,provider.resource,now)
    return WireRequest(provider.resource,body,tuple(sorted(headers.items())))


@dataclass(frozen=True)
class PendingInitialize:
    lease: TokenLease = field(repr=False)
    request_id: int
    request: WireRequest = field(repr=False)


def prepare_initialize(lease: TokenLease, request_id: int, now: datetime) -> PendingInitialize:
    # One explicitly selected legacy protocol; no automatic downgrade.
    return PendingInitialize(lease,request_id,_wire(lease,initialize_request(request_id,"2025-11-25"),now))

@dataclass(frozen=True)
class BoundSession:
    lease: TokenLease = field(repr=False)
    session: LegacySession = field(repr=False)
    last_id: int
    ready: bool=False


def accept_initialize(pending: PendingInitialize, reply: ResponseEnvelope, now: datetime) -> BoundSession:
    if (type(pending) is not PendingInitialize
            or not {"request_id", "request", "lease"} <= vars(pending).keys()
            or type(pending.request_id) is not int
            or not _wire_matches(pending.request, prepare_initialize(pending.lease,pending.request_id,now).request)):
        raise HttpDenied("HTTP_INITIALIZE_BINDING_DENIED")
    body=rpc_response(reply,pending.request_id)
    caps=initialize_result(body,pending.request_id,"2025-11-25")
    session=LegacySession(caps,response_header(reply,"Mcp-Session-Id"))
    return BoundSession(pending.lease,session,pending.request_id)


def _check_session_reply(bound: BoundSession, reply: ResponseEnvelope) -> None:
    received=response_header(reply,"Mcp-Session-Id")
    if received is not None and received!=bound.session.session_id:
        raise HttpDenied("HTTP_SESSION_MISMATCH")

def require_bound_session(bound: BoundSession) -> BoundSession:
    if (type(bound) is not BoundSession or not {"ready", "last_id", "session"} <= vars(bound).keys()
            or type(bound.ready) is not bool
            or type(bound.last_id) is not int or not 1 <= bound.last_id <= 2**31-1):
        raise HttpDenied("HTTP_SESSION_STATE_DENIED")
    require_legacy_session(bound.session)
    if bound.session.capabilities.version != "2025-11-25":
        raise HttpDenied("HTTP_SESSION_PROTOCOL_DENIED")
    try:
        require_token_lease(bound.lease)
    except (ValueError, TypeError, AttributeError):
        raise HttpDenied("HTTP_SESSION_LEASE_DENIED") from None
    return bound


def prepare_initialized(bound: BoundSession, now: datetime) -> WireRequest:
    require_bound_session(bound)
    if bound.ready:
        raise HttpDenied("HTTP_SESSION_STATE_DENIED")
    return _wire(bound.lease,initialized_notification(bound.session),now,bound.session)


def accept_initialized(bound: BoundSession, request: WireRequest, reply: ResponseEnvelope, now: datetime) -> BoundSession:
    if not _wire_matches(request, prepare_initialized(bound,now)):
        raise HttpDenied("HTTP_NOTIFICATION_BINDING_DENIED")
    _check_session_reply(bound,reply)
    notification_response(reply)
    return BoundSession(bound.lease,bound.session,bound.last_id,True)

@dataclass(frozen=True)
class PendingList:
    bound: BoundSession = field(repr=False)
    inventory: ToolInventory = field(repr=False)
    request_id: int
    request: WireRequest = field(repr=False)


def prepare_list(bound: BoundSession, inventory: ToolInventory, request_id: int, now: datetime) -> PendingList:
    require_bound_session(bound)
    if (not bound.ready
            or type(request_id) is not int or request_id!=bound.last_id+1
            or not isinstance(inventory,ToolInventory) or bound.session.capabilities.list_changed):
        raise HttpDenied("HTTP_LIST_STATE_DENIED")
    return PendingList(bound,inventory,request_id,_wire(bound.lease,list_request(bound.session,request_id,inventory),now,bound.session))


def accept_list(pending: PendingList, reply: ResponseEnvelope, now: datetime) -> tuple[BoundSession,ToolInventory]:
    if (type(pending) is not PendingList
            or not {"request_id", "request", "bound", "inventory"} <= vars(pending).keys()
            or type(pending.request_id) is not int
            or not _wire_matches(pending.request,
                                 prepare_list(pending.bound,pending.inventory,pending.request_id,now).request)):
        raise HttpDenied("HTTP_LIST_BINDING_DENIED")
    bound=pending.bound
    _check_session_reply(bound,reply)
    body=rpc_response(reply,pending.request_id)
    cursor=pending.inventory.cursors[-1] if pending.inventory.cursors else None
    inventory=append_page(pending.inventory,body,pending.request_id,cursor)
    return BoundSession(bound.lease,bound.session,pending.request_id,True),inventory

class InventoryGuard:
    """Single process, one pending exact list request; no live dispatch or authority."""
    def __init__(self,bound: BoundSession):
        require_bound_session(bound)
        if not bound.ready:
            raise HttpDenied("HTTP_SESSION_STATE_DENIED")
        self._bound=bound
        self._inventory=ToolInventory()
        self._pin: tuple | None = self._snapshot((bound, self._inventory))
        self._pending: PendingList | None=None
        self._pending_pin: tuple | None = None
        self._held=False
        self._last_now: datetime | None = bound.lease.received_at
        self._lock=Lock()

    @staticmethod
    def _snapshot(value: object) -> tuple:
        return offline_pin(value, (BoundSession, LegacySession, LegacyCapabilities, TokenLease,
                                  TokenPolicy, PublicClient, SecretTokens, ToolInventory,
                                  ListedTool, PendingList, WireRequest), allow_tuples=True)

    def _hold(self) -> None:
        self._held = True
        self._bound = None
        self._pending = None
        self._pin = None
        self._pending_pin = None
        self._last_now = None

    def _clock(self, now: datetime) -> None:
        if (self._last_now is None or type(now) is not datetime
                or now.tzinfo is not timezone.utc or now < self._last_now):
            self._hold()
            raise HttpDenied("HTTP_INVENTORY_CLOCK_ROLLBACK")
        self._last_now = now

    def _check(self) -> None:
        try:
            if self._pin != self._snapshot((self._bound, self._inventory)):
                raise HttpDenied("HTTP_INVENTORY_BINDING_DRIFT")
        except (ValueError, TypeError, AttributeError):
            self._hold()
            raise HttpDenied("HTTP_INVENTORY_BINDING_DRIFT") from None

    def begin(self,now: datetime) -> PendingList:
        with self._lock:
            if self._held or self._pending is not None:
                raise HttpDenied("HTTP_INVENTORY_HOLD")
            self._check()
            self._clock(now)
            if self._inventory.complete:
                raise HttpDenied("HTTP_INVENTORY_HOLD")
            try:
                pending=prepare_list(self._bound,self._inventory,self._bound.last_id+1,now)
                pin=self._snapshot(pending)
            except BaseException:
                self._hold()
                raise
            self._pending=pending
            self._pending_pin=pin
            return pending

    def complete(self,pending: PendingList,reply: ResponseEnvelope,now: datetime) -> ToolInventory:
        with self._lock:
            if self._held or self._pending is None or pending is not self._pending:
                raise HttpDenied("HTTP_INVENTORY_HOLD")
            try:
                self._check()
                self._clock(now)
                if self._pending_pin != self._snapshot(pending):
                    raise HttpDenied("HTTP_INVENTORY_BINDING_DRIFT")
                self._bound,self._inventory=accept_list(pending,reply,now)
                self._pin = self._snapshot((self._bound, self._inventory))
            except BaseException:
                self._hold()
                raise
            self._pending=None
            self._pending_pin = None
            if self._inventory.complete:
                self._hold()
            return self._inventory

    def abandon_ambiguous(self,pending: PendingList) -> None:
        with self._lock:
            if self._pending is None or pending is not self._pending:
                raise HttpDenied("HTTP_INVENTORY_HOLD")
            self._hold()
