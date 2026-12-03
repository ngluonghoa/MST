"""§879–888 synthetic shared-liquidity matching; not exchange priority or trade authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime

from .contracts import Strategy
from .replay import require_utc
from .vn_backtest_execution_fixture import VNAction
from .synthetic_execution659 import (
    OrderIntent660, Liquidity663, Terminal666, SimulatedFill665,
    OrderState666, _eligible664, _identifier, simulate_fill665, reconcile_order666,
)
from .synthetic_multisession729 import SessionEvidence729
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class Contender879:
    order: OrderIntent660
    tie_priority: int

    def __post_init__(self) -> None:
        if type(self.order) is not OrderIntent660:
            raise ValueError("MST_879_EXACT_ORDER")
        self.order.__post_init__()
        if type(self.tie_priority) is not int or not 0 <= self.tie_priority < 4096:
            raise ValueError("MST_879_EXPLICIT_FIXTURE_PRIORITY")

    @property
    def key(self) -> tuple[datetime, int]:
        return self.order.submitted_utc, self.tie_priority

@dataclass(frozen=True)
class Pool880:
    instrument: str
    strategy: Strategy
    side: VNAction
    evidence: SessionEvidence729
    cutoff: datetime
    complete_fixture_inventory: bool

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if not _identifier(self.instrument) or type(self.strategy) is not Strategy or type(self.side) is not VNAction:
            raise ValueError("MST_880_EXACT_SCOPE")
        if type(self.evidence) is not SessionEvidence729 or self.complete_fixture_inventory is not True:
            raise ValueError("MST_880_EXPLICIT_COMPLETE_FIXTURE")
        self.evidence.__post_init__()
        self._coverage()
        self._quotes()

    def _coverage(self) -> None:
        s = self.evidence.session
        if not s.opened_utc <= self.cutoff <= s.closed_utc:
            raise ValueError("MST_880_SESSION_CUTOFF")
        if self.evidence.observed_through != self.cutoff:
            raise ValueError("MST_880_EXACT_COVERAGE")

    def _quotes(self) -> None:
        prior: datetime | None = None
        for q in self.evidence.observations:
            if (q.instrument_id,q.action) != (self.instrument,self.side):
                raise ValueError("MST_880_EXACT_SHARED_POOL")
            if q.known_utc != q.event_utc:
                raise ValueError("MST_880_DELAYED_QUOTE_UNSUPPORTED")
            if prior is not None and q.event_utc <= prior:
                raise ValueError("MST_880_STRICT_QUOTE_ORDER")
            if not self.evidence.terms.price_valid(q.price):
                raise ValueError("MST_880_PRICE_GRID")
            prior = q.event_utc

@dataclass(frozen=True)
class Queue881:
    pool: Pool880
    contenders: tuple[Contender879, ...]

    def __post_init__(self) -> None:
        if type(self.pool) is not Pool880:
            raise ValueError("MST_881_EXACT_POOL")
        self.pool.__post_init__()
        if type(self.contenders) is not tuple or not 1 <= len(self.contenders) <= 256:
            raise ValueError("MST_881_BOUNDED_QUEUE")
        for c in self.contenders:
            self._contender(c)
        self._unique()

    def _contender(self, c: Contender879) -> None:
        if type(c) is not Contender879:
            raise ValueError("MST_881_EXACT_CONTENDER")
        c.__post_init__()
        o,p = c.order,self.pool
        if (o.instrument_id,o.venue,o.action,o.plan.strategy) != (
                p.instrument,p.evidence.session.venue,p.side,p.strategy):
            raise ValueError("MST_881_EXACT_COMPETING_SCOPE")
        if o.submitted_utc > p.cutoff:
            raise ValueError("MST_881_FUTURE_ORDER")
        terms = p.evidence.terms
        if o.shares % terms.lot or not terms.price_valid(o.limit):
            raise ValueError("MST_881_EXACT_LOT_LIMIT")

    def _unique(self) -> None:
        keys = tuple(c.key for c in self.contenders)
        if keys != tuple(sorted(set(keys))):
            raise ValueError("MST_881_EXPLICIT_CANONICAL_PRIORITY")
        if len({c.order.order_id for c in self.contenders}) != len(keys):
            raise ValueError("MST_881_DUPLICATE_ORDER")
        if len({c.order.alert_id for c in self.contenders}) != len(keys):
            raise ValueError("MST_881_DUPLICATE_ALERT")

@dataclass(frozen=True)
class Terminals882:
    queue: Queue881
    terminals: tuple[Terminal666, ...]

    def __post_init__(self) -> None:
        if type(self.queue) is not Queue881:
            raise ValueError("MST_882_EXACT_QUEUE")
        self.queue.__post_init__()
        if type(self.terminals) is not tuple or len(self.terminals) > len(self.queue.contenders):
            raise ValueError("MST_882_BOUNDED_TERMINALS")
        orders = {c.order.order_id:c.order for c in self.queue.contenders}
        ids: list[str] = []
        for t in self.terminals:
            self._terminal(t,orders)
            ids.append(t.order_id)
        if ids != sorted(set(ids)):
            raise ValueError("MST_882_CANONICAL_TERMINAL_IDS")

    def _terminal(self,t: Terminal666,orders: dict[str,OrderIntent660]) -> None:
        if type(t) is not Terminal666:
            raise ValueError("MST_882_EXACT_TERMINAL")
        t.__post_init__()
        if t.order_id not in orders:
            raise ValueError("MST_882_FOREIGN_TERMINAL")
        o = orders[t.order_id]
        if t.event_utc != t.known_utc:
            raise ValueError("MST_882_DELAYED_TERMINAL_UNSUPPORTED")
        if not o.submitted_utc <= t.event_utc < o.expires_utc or t.known_utc > self.queue.pool.cutoff:
            raise ValueError("MST_882_CAUSAL_TERMINAL")

    def terminal_for(self,order_id: str) -> Terminal666 | None:
        return next((t for t in self.terminals if t.order_id == order_id),None)
