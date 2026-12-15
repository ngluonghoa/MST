"""Observed-provider, single-use MCP session composition; caller bytes only.

No network dispatch, transport attestation, credential storage, consent or authority.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from hashlib import sha256
import re
from threading import Lock

from scripts.mst_remote_mcp_observed1244 import (
    ObservedLease, require_observed_lease, observed_initialize, auth_snapshot,
)
from scripts.mst_remote_mcp_token1179 import bearer_value
from scripts.mst_remote_mcp_http1219 import (
    PendingInitialize, BoundSession, WireRequest, PendingList, ResponseEnvelope,
    accept_initialize, prepare_initialized, accept_initialized, prepare_list,
    accept_list, response_header, rpc_response,
)
from scripts.mst_remote_mcp_runtime1189 import (
    ToolInventory, ReviewedReadTool, ArgumentRule, ReadCallIntent, LegacySession, LegacyCapabilities,
    require_reviewed_tool, prepare_read_call, read_result,
)
from scripts.mst_remote_mcp_evidence1239 import canonical_bytes
from scripts.mst_remote_mcp_schema1264 import SchemaDenied, schema_rows, require_schema_rules
from scripts.mst_remote_mcp_output1274 import OutputDenied, output_rows, prepare_output, validate_output
from scripts.mst_remote_mcp_result1284 import ResultDenied, checked_representation
from scripts.mst_remote_mcp_binding1294 import wire_snapshot, BindingDenied, inventory_snapshot, tool_snapshot, rules_snapshot, read_wire_snapshot


class ObservedRuntimeDenied(ValueError):
    """Fixed, redacted diagnostic."""


@dataclass(frozen=True)
class RuntimeReview:
    provider: str
    inventory_sha256: str
    tool: ReviewedReadTool = field(repr=False)
    rules: tuple[ArgumentRule, ...] = field(repr=False)
    output_schema_sha256: str | None = None


class ObservedRuntime:
    """One process-local session, one pending request, no transport."""

    def __init__(self, value: ObservedLease, now: datetime):
        self._value: ObservedLease | None = require_observed_lease(value)
        self._lease_pin = auth_snapshot(self._value)
        self._bound: BoundSession | None = None
        self._bound_pin: tuple | None = None
        self._inventory = ToolInventory()
        self._inventory_pin: tuple | None = inventory_snapshot(self._inventory)
        self._schemas: dict[str, bytes] = {}
        self._outputs: dict[str, bytes | None] = {}
        self._review: RuntimeReview | None = None
        self._review_pin: tuple | None = None
        self._pending: object | None = None
        self._read_wire: tuple | None = None
        self._phase_wire: tuple | None = None
        self._phase = "NEW"
        self._lock = Lock()
        self._last_now: datetime | None = None
        self._live(now)

    def _terminal(self, phase: str) -> None:
        # Drop owned references; Python cannot guarantee physical memory erasure.
        self._value = None
        self._lease_pin = None
        self._bound = None
        self._bound_pin = None
        self._inventory = ToolInventory()
        self._inventory_pin = None
        self._schemas.clear()
        self._outputs.clear()
        self._review = None
        self._review_pin = None
        self._pending = None
        self._read_wire = None
        self._phase_wire = None
        self._last_now = None
        self._phase = phase

    @staticmethod
    def _snapshot_bound(bound: BoundSession) -> tuple:
        if (type(bound) is not BoundSession
                or not {"lease", "session", "last_id", "ready"} <= vars(bound).keys()
                or type(bound.session) is not LegacySession
                or not {"capabilities", "session_id"} <= vars(bound.session).keys()
                or type(bound.session.capabilities) is not LegacyCapabilities
                or not {"version", "tools_supported", "list_changed"} <= vars(bound.session.capabilities).keys()
                or type(bound.last_id) is not int or type(bound.ready) is not bool):
            raise BindingDenied("BINDING_SESSION_DENIED")
        session = bound.session
        caps = session.capabilities
        if (type(caps.version) is not str or type(caps.tools_supported) is not bool
                or type(caps.list_changed) is not bool
                or (session.session_id is not None and type(session.session_id) is not str)):
            raise BindingDenied("BINDING_SESSION_DENIED")
        return (caps.version, caps.tools_supported, caps.list_changed,
                session.session_id, bound.last_id, bound.ready)

    def _set_bound(self, bound: BoundSession) -> None:
        pin = self._snapshot_bound(bound)
        self._bound = bound
        self._bound_pin = pin

    def _live(self, now: datetime) -> ObservedLease:
        if self._value is None:
            raise ObservedRuntimeDenied("RUNTIME_TERMINAL")
        try:
            v = require_observed_lease(self._value)
            if self._lease_pin != auth_snapshot(v):
                raise BindingDenied("BINDING_LEASE_DRIFT")
            c = v.lease.policy.client
            bearer_value(v.lease, c, c.resource, now)
            if self._last_now is not None and now < self._last_now:
                raise BindingDenied("BINDING_CLOCK_ROLLBACK")
            if self._bound is not None:
                if self._bound.lease is not v.lease:
                    raise ObservedRuntimeDenied("RUNTIME_LEASE_DRIFT")
                if self._bound_pin != self._snapshot_bound(self._bound):
                    raise BindingDenied("BINDING_SESSION_DRIFT")
            self._last_now = now
            return v
        except (ValueError, TypeError, AttributeError):
            self._terminal("HELD")
            raise ObservedRuntimeDenied("RUNTIME_LEASE_DENIED") from None

    def _expect(self, *phases: str) -> None:
        if self._phase not in phases or self._pending is not None:
            raise ObservedRuntimeDenied("RUNTIME_PHASE_DENIED")

    def _match(self, phase: str, pending: object) -> None:
        if self._phase != phase or self._pending is None or pending is not self._pending:
            raise ObservedRuntimeDenied("RUNTIME_PENDING_DENIED")

    def begin_initialize(self, request_id: int, now: datetime) -> PendingInitialize:
        with self._lock:
            self._expect("NEW")
            v = self._live(now)
            p = observed_initialize(v, request_id, now)
            self._phase_wire = (p.request_id, wire_snapshot(p.request))
            self._pending = p
            return p

    def complete_initialize(self, pending: PendingInitialize, reply: ResponseEnvelope,
                            now: datetime) -> None:
        with self._lock:
            self._match("NEW", pending)
            try:
                v = self._live(now)
                if self._phase_wire != (pending.request_id, wire_snapshot(pending.request)):
                    raise BindingDenied("BINDING_INITIALIZE_DRIFT")
                bound = accept_initialize(pending, reply, now)
                caps = bound.session.capabilities
                if (bound.lease is not v.lease or bound.ready
                        or not caps.tools_supported or caps.list_changed):
                    raise ObservedRuntimeDenied("RUNTIME_CAPABILITY_HOLD")
                self._set_bound(bound)
                self._pending = None
                self._phase_wire = None
                self._phase = "INITIALIZED"
            except (ValueError, TypeError, AttributeError):
                self._terminal("HELD")
                raise ObservedRuntimeDenied("RUNTIME_INITIALIZE_DENIED") from None

    def begin_notification(self, now: datetime) -> WireRequest:
        with self._lock:
            self._expect("INITIALIZED")
            self._live(now)
            if self._bound is None:
                raise ObservedRuntimeDenied("RUNTIME_SESSION_DENIED")
            p = prepare_initialized(self._bound, now)
            self._phase_wire = wire_snapshot(p)
            self._pending = p
            return p

    def complete_notification(self, pending: WireRequest, reply: ResponseEnvelope,
                              now: datetime) -> None:
        with self._lock:
            self._match("INITIALIZED", pending)
            try:
                v = self._live(now)
                if self._bound is None:
                    raise ObservedRuntimeDenied("RUNTIME_SESSION_DENIED")
                if self._phase_wire != wire_snapshot(pending):
                    raise BindingDenied("BINDING_NOTIFICATION_DRIFT")
                bound = accept_initialized(self._bound, pending, reply, now)
                if bound.lease is not v.lease or not bound.ready:
                    raise ObservedRuntimeDenied("RUNTIME_SESSION_DENIED")
                self._set_bound(bound)
                self._pending = None
                self._phase_wire = None
                self._phase = "READY"
            except (ValueError, TypeError, AttributeError):
                self._terminal("HELD")
                raise ObservedRuntimeDenied("RUNTIME_NOTIFICATION_DENIED") from None

    def _require_inventory_pin(self) -> None:
        try:
            if self._inventory_pin != inventory_snapshot(self._inventory):
                raise BindingDenied("BINDING_INVENTORY_DRIFT")
        except (ValueError, TypeError, AttributeError):
            self._terminal("HELD")
            raise ObservedRuntimeDenied("RUNTIME_INVENTORY_DRIFT") from None

    def begin_list(self, now: datetime) -> PendingList:
        with self._lock:
            self._expect("READY", "PAGING")
            self._live(now)
            if self._bound is None:
                raise ObservedRuntimeDenied("RUNTIME_SESSION_DENIED")
            self._require_inventory_pin()
            p = prepare_list(self._bound, self._inventory, self._bound.last_id + 1, now)
            self._phase_wire = (p.request_id, wire_snapshot(p.request))
            self._pending = p
            return p

    def complete_list(self, pending: PendingList, reply: ResponseEnvelope,
                      now: datetime) -> ToolInventory:
        with self._lock:
            if self._phase not in ("READY", "PAGING"):
                raise ObservedRuntimeDenied("RUNTIME_PHASE_DENIED")
            self._match(self._phase, pending)
            try:
                v = self._live(now)
                self._require_inventory_pin()
                if pending.bound is not self._bound or pending.inventory is not self._inventory:
                    raise ObservedRuntimeDenied("RUNTIME_INVENTORY_DRIFT")
                if self._phase_wire != (pending.request_id, wire_snapshot(pending.request)):
                    raise BindingDenied("BINDING_LIST_DRIFT")
                bound, inventory = accept_list(pending, reply, now)
                if (bound.lease is not v.lease or not bound.ready
                        or (not inventory.complete and inventory.pages >= 5)):
                    raise ObservedRuntimeDenied("RUNTIME_INVENTORY_HOLD")
                body = rpc_response(reply, pending.request_id)
                rows = schema_rows(body, pending.request_id)
                outputs = dict(output_rows(body, pending.request_id))
                if set(outputs) & set(self._outputs):
                    raise OutputDenied("OUTPUT_PAGE_DRIFT")
                self._outputs.update(outputs)
                schemas = dict(rows)
                if set(schemas) & set(self._schemas):
                    raise SchemaDenied("SCHEMA_PAGE_DRIFT")
                self._schemas.update(schemas)
                if set(self._schemas) != {t.name for t in inventory.tools} or set(self._outputs) != set(self._schemas):
                    raise SchemaDenied("SCHEMA_INVENTORY_DRIFT")
                self._set_bound(bound)
                self._inventory = inventory
                self._inventory_pin = inventory_snapshot(inventory)
                self._pending = None
                self._phase_wire = None
                self._phase = "INVENTORY" if inventory.complete else "PAGING"
                return inventory
            except (ValueError, TypeError, AttributeError):
                self._terminal("HELD")
                raise ObservedRuntimeDenied("RUNTIME_LIST_DENIED") from None

    def _inventory_digest(self) -> str:
        self._require_inventory_pin()
        if not self._inventory.complete or self._bound is None:
            raise ObservedRuntimeDenied("RUNTIME_INVENTORY_DENIED")
        if set(self._outputs) != {t.name for t in self._inventory.tools}:
            raise OutputDenied("OUTPUT_INVENTORY_DRIFT")
        rows = [{"name": t.name, "schema_sha256": t.schema_sha256,
                 "output_schema_sha256": self._output_digest(t.name)}
                for t in self._inventory.tools]
        return sha256(canonical_bytes({"provider": self._bound.lease.policy.client.provider,
                                      "last_id": self._bound.last_id, "tools": rows})).hexdigest()

    def _output_digest(self, name: str) -> str | None:
        if name not in self._outputs:
            raise OutputDenied("OUTPUT_INVENTORY_DRIFT")
        body = self._outputs[name]
        return sha256(body).hexdigest() if body is not None else None

    @staticmethod
    def _review_snapshot(review: RuntimeReview) -> tuple:
        if (type(review) is not RuntimeReview
                or not {"provider", "inventory_sha256", "tool", "rules", "output_schema_sha256"} <= vars(review).keys()
                or type(review.provider) is not str
                or type(review.inventory_sha256) is not str
                or not re.fullmatch(r"[0-9a-f]{64}", review.inventory_sha256)
                or (review.output_schema_sha256 is not None and
                    (type(review.output_schema_sha256) is not str
                     or not re.fullmatch(r"[0-9a-f]{64}", review.output_schema_sha256)))):
            raise BindingDenied("BINDING_REVIEW_IDENTITY_DENIED")
        tool = tool_snapshot(review.tool)
        if review.provider != tool[0]:
            raise BindingDenied("BINDING_REVIEW_IDENTITY_DENIED")
        return (review.provider, review.inventory_sha256, tool,
                rules_snapshot(review.rules), review.output_schema_sha256)

    def _require_review_pin(self, review: RuntimeReview) -> None:
        try:
            if self._review_pin != self._review_snapshot(review):
                raise BindingDenied("BINDING_REVIEW_DRIFT")
        except (ValueError, TypeError, AttributeError):
            self._terminal("HELD")
            raise ObservedRuntimeDenied("RUNTIME_REVIEW_DRIFT") from None

    def review_tool(self, tool: ReviewedReadTool, rules: tuple[ArgumentRule, ...],
                    now: datetime) -> RuntimeReview:
        """Explicit caller review, not provider consent or proof of read-only semantics."""
        with self._lock:
            self._expect("INVENTORY")
            v = self._live(now)
            self._require_inventory_pin()
            if (type(tool) is not ReviewedReadTool or type(rules) is not tuple
                    or len(rules) > 16 or any(type(r) is not ArgumentRule for r in rules)
                    or any(type(getattr(r, "name", None)) is not str
                           or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", r.name) for r in rules)
                    or len({r.name for r in rules}) != len(rules)):
                raise ObservedRuntimeDenied("RUNTIME_REVIEW_DENIED")
            provider = v.lease.policy.client.provider
            require_reviewed_tool(tool, provider, self._inventory)
            require_schema_rules(self._schemas.get(tool.name, b""), tool.schema_sha256, rules)
            digest = self._output_digest(tool.name)
            if digest is not None:
                prepare_output(self._outputs[tool.name], digest)
            review = RuntimeReview(provider, self._inventory_digest(), tool, rules, digest)
            self._review_pin = self._review_snapshot(review)
            self._review = review
            self._phase = "REVIEWED"
            return review

    def begin_read(self, review: RuntimeReview, args: dict[str, object],
                   now: datetime) -> ReadCallIntent:
        with self._lock:
            self._expect("REVIEWED")
            v = self._live(now)
            if self._review is None or review is not self._review or self._bound is None:
                raise ObservedRuntimeDenied("RUNTIME_REVIEW_DRIFT")
            self._require_review_pin(review)
            if (review.inventory_sha256 != self._inventory_digest()
                    or review.provider != v.lease.policy.client.provider):
                self._terminal("HELD")
                raise ObservedRuntimeDenied("RUNTIME_REVIEW_DRIFT")
            try:
                require_schema_rules(self._schemas.get(review.tool.name, b""),
                                     review.tool.schema_sha256, review.rules)
                if self._output_digest(review.tool.name) != review.output_schema_sha256:
                    raise OutputDenied("OUTPUT_REVIEW_DRIFT")
                if review.output_schema_sha256 is not None:
                    prepare_output(self._outputs[review.tool.name], review.output_schema_sha256)
            except ValueError:
                self._terminal("HELD")
                raise SchemaDenied("SCHEMA_READ_REVALIDATION_DENIED") from None
            p = prepare_read_call(v.lease, self._bound.session, review.tool,
                                  self._inventory, review.rules, args,
                                  self._bound.last_id + 1, now)
            if p.resource != v.lease.policy.client.resource or p.provider != review.provider:
                raise ObservedRuntimeDenied("RUNTIME_READ_BINDING_DENIED")
            self._read_wire = read_wire_snapshot(p)
            self._pending = p
            return p

    def complete_read(self, pending: ReadCallIntent, reply: ResponseEnvelope,
                      now: datetime) -> tuple[dict[str, object], dict[str, object]]:
        with self._lock:
            self._match("REVIEWED", pending)
            try:
                v = self._live(now)
                if self._bound is None or self._review is None:
                    raise ObservedRuntimeDenied("RUNTIME_READ_BINDING_DENIED")
                self._require_review_pin(self._review)
                if self._read_wire != read_wire_snapshot(pending):
                    raise ObservedRuntimeDenied("RUNTIME_READ_WIRE_DRIFT")
                if (pending.request_id != self._bound.last_id + 1
                        or pending.provider != v.lease.policy.client.provider
                        or pending.resource != v.lease.policy.client.resource
                        or self._review.inventory_sha256 != self._inventory_digest()):
                    raise ObservedRuntimeDenied("RUNTIME_READ_BINDING_DENIED")
                session = response_header(reply, "Mcp-Session-Id")
                if session is not None and session != self._bound.session.session_id:
                    raise ObservedRuntimeDenied("RUNTIME_SESSION_DRIFT")
                body = rpc_response(reply, pending.request_id)
                checked, representation = checked_representation(body, pending.request_id)
                data, receipt = read_result(pending, body)
                if canonical_bytes(data) != canonical_bytes(checked):
                    raise ResultDenied("RESULT_REPRESENTATION_DRIFT")
                receipt.update(representation)
                name = self._review.tool.name
                digest = self._review.output_schema_sha256
                if self._output_digest(name) != digest:
                    raise OutputDenied("OUTPUT_REVIEW_DRIFT")
                if digest is not None:
                    validate_output(self._outputs[name], digest, data)
                receipt = dict(receipt, authenticated=False, live_market_data_read=False,
                               output_schema_sha256=digest,
                               output_schema_conformant=digest is not None,
                               review_binding_verified=True)
                self._terminal("RESULT")
                return data, receipt
            except (ValueError, TypeError, AttributeError):
                self._terminal("HELD")
                raise ObservedRuntimeDenied("RUNTIME_READ_RESPONSE_DENIED") from None

    def abandon_ambiguous(self, pending: object) -> None:
        """Never retry a possibly dispatched request or reopen this session."""
        with self._lock:
            if self._pending is None or pending is not self._pending:
                raise ObservedRuntimeDenied("RUNTIME_PENDING_DENIED")
            self._terminal("HELD")

    def close(self) -> None:
        """Local reference disposal only; not token revocation or secure erasure."""
        with self._lock:
            if self._phase not in ("HELD", "RESULT", "CLOSED"):
                self._terminal("CLOSED")

    def status(self) -> dict[str, object]:
        """Fixed lifecycle diagnostics, never tokens, URLs, session IDs or remote data."""
        with self._lock:
            return {"phase": self._phase, "pending": self._pending is not None,
                    "authenticated": False, "live_market_data_read": False,
                    "transport_verified": False, "source_qualified": False,
                    "retention_authorized": False, "cache_publication_authorized": False,
                    "trading_authorized": False}
