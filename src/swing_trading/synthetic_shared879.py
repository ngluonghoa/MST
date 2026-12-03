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

Remaining883 = tuple[tuple[str,int],...]


def initial_remaining883(queue: Queue881) -> Remaining883:
    if type(queue) is not Queue881:
        raise ValueError("MST_883_EXACT_QUEUE")
    queue.__post_init__()
    return tuple((c.order.order_id,c.order.shares) for c in queue.contenders)


def _remaining883(queue: Queue881,remaining: Remaining883) -> None:
    if type(remaining) is not tuple or len(remaining) != len(queue.contenders):
        raise ValueError("MST_883_EXACT_REMAINING_INVENTORY")
    for pair,c in zip(remaining,queue.contenders):
        if type(pair) is not tuple or len(pair) != 2 or pair[0] != c.order.order_id:
            raise ValueError("MST_883_EXACT_REMAINING_ID")
        n = pair[1]
        if type(n) is not int or not 0 <= n <= c.order.shares or n % queue.pool.evidence.terms.lot:
            raise ValueError("MST_883_EXACT_REMAINING_LOTS")


def eligible883(inventory: Terminals882,quote: Liquidity663,remaining: Remaining883) -> tuple[str,...]:
    if type(inventory) is not Terminals882:
        raise ValueError("MST_883_EXACT_TERMINALS")
    inventory.__post_init__()
    q = inventory.queue
    _remaining883(q,remaining)
    if type(quote) is not Liquidity663 or quote not in q.pool.evidence.observations:
        raise ValueError("MST_883_EXACT_POOL_QUOTE")
    return tuple(c.order.order_id for c,(_,n) in zip(q.contenders,remaining)
                 if n and _eligible883(inventory,c.order,quote))


def _eligible883(inventory: Terminals882,order: OrderIntent660,quote: Liquidity663) -> bool:
    terminal = inventory.terminal_for(order.order_id)
    if terminal is not None and terminal.event_utc <= quote.event_utc:
        return False
    p = inventory.queue.pool
    return _eligible664(order,p.evidence.terms,p.evidence.session,quote,p.cutoff)

@dataclass(frozen=True)
class Allocation884:
    observation_id: str
    capacity: int
    fills: tuple[SimulatedFill665,...]
    unallocated: int
    remaining: Remaining883


def _allocate884(inventory: Terminals882,quote: Liquidity663,remaining: Remaining883) -> Allocation884:
    p = inventory.queue.pool
    available = quote.available_shares
    amounts = dict(remaining)
    fills: list[SimulatedFill665] = []
    for c in inventory.queue.contenders:
        o = c.order
        if available < p.evidence.terms.lot:
            break
        if amounts[o.order_id] and _eligible883(inventory,o,quote):
            fill = _fill884(p,o,quote,available,amounts[o.order_id])
            fills.append(fill)
            amounts[o.order_id] -= fill.shares
            available -= fill.shares
    return Allocation884(quote.observation_id,quote.available_shares,tuple(fills),available,
                         tuple((key,amounts[key]) for key,_ in remaining))


def _fill884(pool: Pool880,order: OrderIntent660,quote: Liquidity663,
             available: int,remaining: int) -> SimulatedFill665:
    reduced = replace(quote,available_shares=available)
    fill = simulate_fill665(order,pool.evidence.terms,pool.evidence.session,(reduced,),
                            pool.cutoff,remaining=remaining,complete_inventory=True)
    if fill is None:
        raise ValueError("MST_884_ELIGIBLE_FILL_REQUIRED")
    return fill


def allocate884(inventory: Terminals882,quote: Liquidity663,remaining: Remaining883) -> Allocation884:
    eligible883(inventory,quote,remaining)
    return _allocate884(inventory,quote,remaining)

def _allocations885(inventory: Terminals882) -> tuple[Allocation884,...]:
    inventory.__post_init__()
    q = inventory.queue
    quotes = q.pool.evidence.observations
    if len(q.contenders)*len(quotes) > 65536:
        raise ValueError("MST_885_BOUNDED_REPLAY_WORK")
    remaining = initial_remaining883(q)
    result: list[Allocation884] = []
    for quote in quotes:
        a = _allocate884(inventory,quote,remaining)
        result.append(a)
        remaining = a.remaining
    return tuple(result)


@dataclass(frozen=True)
class Replay885:
    inventory: Terminals882
    allocations: tuple[Allocation884,...]

    def __post_init__(self) -> None:
        if type(self.inventory) is not Terminals882:
            raise ValueError("MST_885_EXACT_INVENTORY")
        if type(self.allocations) is not tuple or self.allocations != _allocations885(self.inventory):
            raise ValueError("MST_885_EXACT_REPLAY_TRACE")


def replay885(inventory: Terminals882) -> Replay885:
    if type(inventory) is not Terminals882:
        raise ValueError("MST_885_TYPED_INVENTORY")
    return Replay885(inventory,_allocations885(inventory))

@dataclass(frozen=True)
class OrderReconciliation886:
    order_id: str
    state: OrderState666
    fill_count: int


def reconcile886(replay: Replay885) -> tuple[OrderReconciliation886,...]:
    if type(replay) is not Replay885:
        raise ValueError("MST_886_EXACT_REPLAY")
    replay.__post_init__()
    e = replay.inventory
    groups: dict[str,list[SimulatedFill665]] = {}
    for a in replay.allocations:
        for f in a.fills:
            groups.setdefault(f.order_id,[]).append(f)
    result: list[OrderReconciliation886] = []
    for c in e.queue.contenders:
        o = c.order
        fills = tuple(groups.get(o.order_id,[]))
        state = reconcile_order666(o,fills,e.queue.pool.cutoff,terminal=e.terminal_for(o.order_id))
        result.append(OrderReconciliation886(o.order_id,state,len(fills)))
    return tuple(result)

from fractions import Fraction
from .synthetic_execution659 import fill_cash667


@dataclass(frozen=True)
class Capacity887:
    supplied: int
    used: int
    unused: int
    requested: int
    filled: int
    outstanding: int
    gross: Fraction
    commission: Fraction
    tax: Fraction
    slippage: Fraction
    cash_delta: Fraction


def capacity887(replay: Replay885) -> Capacity887:
    orders = reconcile886(replay)
    p = replay.inventory.queue.pool
    supplied = sum(a.capacity for a in replay.allocations)
    unused = sum(a.unallocated for a in replay.allocations)
    fills = tuple(f for a in replay.allocations for f in a.fills)
    used = sum(f.shares for f in fills)
    filled = sum(r.state.filled for r in orders)
    outstanding = sum(r.state.remaining for r in orders)
    requested = sum(c.order.shares for c in replay.inventory.queue.contenders)
    if supplied != used+unused or used != filled or requested != filled+outstanding:
        raise ValueError("MST_887_CONSERVATION")
    cash = tuple(fill_cash667(f,p.evidence.terms,p.cutoff) for f in fills)
    return Capacity887(supplied,used,unused,requested,filled,outstanding,
                       sum((c.gross for c in cash),Fraction(0)),sum((c.commission for c in cash),Fraction(0)),
                       sum((c.tax for c in cash),Fraction(0)),sum((c.slippage for c in cash),Fraction(0)),
                       sum((c.cash_delta for c in cash),Fraction(0)))

@dataclass(frozen=True)
class SharedReport888:
    evidence_digest: str
    orders: tuple[OrderReconciliation886,...]
    capacity: Capacity887

    @property
    def scope(self) -> str:
        return "SYNTHETIC_SINGLE_SESSION_SHARED_LIQUIDITY_ONLY"

    @property
    def actual_exchange_priority_verified(self) -> bool:
        return False

    @property
    def capital_or_settlement_verified(self) -> bool:
        return False

    @property
    def decision(self) -> str:
        return "NO_TRADE"


def shared_report888(replay: Replay885) -> SharedReport888:
    orders = reconcile886(replay)
    capacity = capacity887(replay)
    return SharedReport888(_digest849(asdict(replay)),orders,capacity)
