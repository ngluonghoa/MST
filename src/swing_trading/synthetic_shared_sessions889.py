"""§889–898 causal synthetic multi-session shared matching; no trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_shared879 import (Pool880, Contender879, Queue881, Terminals882,
                                 Allocation884, _allocate884, Remaining883)
from .synthetic_execution659 import (Terminal666, SimulatedFill665,
                                     OrderState666, reconcile_order666, fill_cash667)
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class Calendar889:
    pools: tuple[Pool880,...]
    cutoff: datetime

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.pools) is not tuple or not 1 <= len(self.pools) <= 64:
            raise ValueError("MST_889_BOUNDED_SESSIONS")
        for pool in self.pools:
            if type(pool) is not Pool880:
                raise ValueError("MST_889_EXACT_POOL")
            pool.__post_init__()
        self._sequence()

    def _sequence(self) -> None:
        for a,b in zip(self.pools,self.pools[1:]):
            x,y = a.evidence.session,b.evidence.session
            if x.closed_utc > y.opened_utc or x.session_index+1 != y.session_index:
                raise ValueError("MST_889_CONSECUTIVE_SESSIONS")
            if a.cutoff != x.closed_utc:
                raise ValueError("MST_889_CLOSED_PRIOR_SESSION")
        if self.pools[-1].cutoff != self.cutoff:
            raise ValueError("MST_889_EXACT_FINAL_CUTOFF")

def _scope890(pool: Pool880) -> tuple[object,...]:
    s,t = pool.evidence.session,pool.evidence.terms
    return pool.instrument,pool.strategy,pool.side,s.venue,s.calendar_revision,t.lot


def validate_scope890(calendar: Calendar889) -> None:
    if type(calendar) is not Calendar889:
        raise ValueError("MST_890_EXACT_CALENDAR")
    calendar.__post_init__()
    expected = _scope890(calendar.pools[0])
    if any(_scope890(p)!=expected for p in calendar.pools):
        raise ValueError("MST_890_STABLE_SHARED_SCOPE")
    ids = tuple(q.observation_id for p in calendar.pools for q in p.evidence.observations)
    if len(set(ids)) != len(ids):
        raise ValueError("MST_890_GLOBAL_QUOTE_ID")

@dataclass(frozen=True)
class Orders891:
    calendar: Calendar889
    contenders: tuple[Contender879,...]

    def __post_init__(self) -> None:
        validate_scope890(self.calendar)
        if type(self.contenders) is not tuple or not 1 <= len(self.contenders) <= 256:
            raise ValueError("MST_891_BOUNDED_CONTENDERS")
        for c in self.contenders:
            self._validate(c)
        self._keys()

    def _validate(self,c: Contender879) -> None:
        if type(c) is not Contender879:
            raise ValueError("MST_891_EXACT_CONTENDER")
        c.__post_init__()
        o = c.order
        p = self.calendar.pools[0]
        if (o.instrument_id,o.venue,o.action,o.plan.strategy)!=(p.instrument,p.evidence.session.venue,p.side,p.strategy):
            raise ValueError("MST_891_EXACT_SCOPE")
        if o.submitted_utc > self.calendar.cutoff or o.expires_utc <= p.evidence.session.opened_utc:
            raise ValueError("MST_891_ORDER_HORIZON")
        if o.shares % p.evidence.terms.lot:
            raise ValueError("MST_891_WHOLE_LOTS")

    def _keys(self) -> None:
        keys = tuple(c.key for c in self.contenders)
        if keys != tuple(sorted(set(keys))):
            raise ValueError("MST_891_CANONICAL_PRIORITY")
        if len({c.order.order_id for c in self.contenders})!=len(keys):
            raise ValueError("MST_891_DUPLICATE_ORDER")
        if len({c.order.alert_id for c in self.contenders})!=len(keys):
            raise ValueError("MST_891_DUPLICATE_ALERT")

@dataclass(frozen=True)
class Study892:
    orders: Orders891
    terminals: tuple[Terminal666,...]

    def __post_init__(self) -> None:
        if type(self.orders) is not Orders891:
            raise ValueError("MST_892_EXACT_ORDERS")
        self.orders.__post_init__()
        if type(self.terminals) is not tuple or len(self.terminals)>len(self.orders.contenders):
            raise ValueError("MST_892_BOUNDED_TERMINALS")
        for t in self.terminals:
            self._validate(t)
        ids = tuple(t.order_id for t in self.terminals)
        if ids!=tuple(sorted(set(ids))):
            raise ValueError("MST_892_CANONICAL_TERMINALS")

    def _validate(self,t: Terminal666) -> None:
        if type(t) is not Terminal666:
            raise ValueError("MST_892_EXACT_TERMINAL")
        t.__post_init__()
        o = next((c.order for c in self.orders.contenders if c.order.order_id==t.order_id),None)
        if o is None:
            raise ValueError("MST_892_FOREIGN_TERMINAL")
        if t.event_utc!=t.known_utc or not o.submitted_utc<=t.event_utc<o.expires_utc:
            raise ValueError("MST_892_CAUSAL_TERMINAL")
        if t.known_utc>self.orders.calendar.cutoff:
            raise ValueError("MST_892_FUTURE_TERMINAL")

def session_queue893(study: Study892,index: int) -> Terminals882 | None:
    if type(study) is not Study892:
        raise ValueError("MST_893_EXACT_STUDY")
    study.__post_init__()
    pools = study.orders.calendar.pools
    if type(index) is not int or not 0<=index<len(pools):
        raise ValueError("MST_893_EXACT_SESSION_INDEX")
    p = pools[index]
    contenders = tuple(c for c in study.orders.contenders if c.order.submitted_utc<=p.cutoff)
    if not contenders:
        return None
    ids = {c.order.order_id for c in contenders}
    terminals = tuple(t for t in study.terminals if t.order_id in ids and t.known_utc<=p.cutoff)
    return Terminals882(Queue881(p,contenders),terminals)

@dataclass(frozen=True)
class SessionTrace894:
    index: int
    opening_remaining: Remaining883
    allocations: tuple[Allocation884,...]
    closing_remaining: Remaining883


def _session894(study: Study892,index: int,amounts: dict[str,int]) -> SessionTrace894:
    p = study.orders.calendar.pools[index]
    q = session_queue893(study,index)
    if q is None:
        empty = tuple(Allocation884(x.observation_id,x.available_shares,(),x.available_shares,())
                      for x in p.evidence.observations)
        return SessionTrace894(index,(),empty,())
    opening = tuple((c.order.order_id,amounts[c.order.order_id]) for c in q.queue.contenders)
    remaining = opening
    rows: list[Allocation884] = []
    for quote in p.evidence.observations:
        a = _allocate884(q,quote,remaining)
        rows.append(a)
        remaining = a.remaining
    amounts.update(remaining)
    return SessionTrace894(index,opening,tuple(rows),remaining)


def traces894(study: Study892) -> tuple[SessionTrace894,...]:
    if type(study) is not Study892:
        raise ValueError("MST_894_EXACT_STUDY")
    study.__post_init__()
    count = sum(len(p.evidence.observations) for p in study.orders.calendar.pools)
    if count*len(study.orders.contenders)>65536:
        raise ValueError("MST_894_BOUNDED_WORK")
    amounts = {c.order.order_id:c.order.shares for c in study.orders.contenders}
    return tuple(_session894(study,i,amounts) for i in range(len(study.orders.calendar.pools)))

@dataclass(frozen=True)
class Replay895:
    study: Study892
    traces: tuple[SessionTrace894,...]

    def __post_init__(self) -> None:
        if type(self.study) is not Study892:
            raise ValueError("MST_895_EXACT_STUDY")
        if type(self.traces) is not tuple or self.traces!=traces894(self.study):
            raise ValueError("MST_895_EXACT_TRACE")


def replay895(study: Study892) -> Replay895:
    return Replay895(study,traces894(study))

@dataclass(frozen=True)
class Lifecycle896:
    order_id: str
    state: OrderState666
    fills: tuple[SimulatedFill665,...]


def lifecycle896(replay: Replay895) -> tuple[Lifecycle896,...]:
    if type(replay) is not Replay895:
        raise ValueError("MST_896_EXACT_REPLAY")
    replay.__post_init__()
    s = replay.study
    grouped: dict[str,list[SimulatedFill665]] = {}
    for trace in replay.traces:
        for a in trace.allocations:
            for f in a.fills:
                grouped.setdefault(f.order_id,[]).append(f)
    terminals = {t.order_id:t for t in s.terminals}
    result = []
    for c in s.orders.contenders:
        o = c.order
        fills = tuple(grouped.get(o.order_id,[]))
        state = reconcile_order666(o,fills,s.orders.calendar.cutoff,terminal=terminals.get(o.order_id))
        result.append(Lifecycle896(o.order_id,state,fills))
    return tuple(result)

@dataclass(frozen=True)
class SessionMetrics897:
    index: int
    supplied: int
    used: int
    unused: int
    gross: Fraction
    commission: Fraction
    tax: Fraction
    slippage: Fraction
    cash_delta: Fraction


def _metrics897(trace: SessionTrace894,pool: Pool880) -> SessionMetrics897:
    supplied = sum(a.capacity for a in trace.allocations)
    unused = sum(a.unallocated for a in trace.allocations)
    fills = tuple(f for a in trace.allocations for f in a.fills)
    used = sum(f.shares for f in fills)
    if supplied!=used+unused:
        raise ValueError("MST_897_CAPACITY_CONSERVATION")
    cash = tuple(fill_cash667(f,pool.evidence.terms,pool.cutoff) for f in fills)
    return SessionMetrics897(trace.index,supplied,used,unused,
        sum((c.gross for c in cash),Fraction(0)),sum((c.commission for c in cash),Fraction(0)),
        sum((c.tax for c in cash),Fraction(0)),sum((c.slippage for c in cash),Fraction(0)),
        sum((c.cash_delta for c in cash),Fraction(0)))


def metrics897(replay: Replay895) -> tuple[SessionMetrics897,...]:
    lifecycle896(replay)
    return tuple(_metrics897(t,p) for t,p in zip(replay.traces,replay.study.orders.calendar.pools))

@dataclass(frozen=True)
class SharedSessions898:
    digest: str
    orders: tuple[Lifecycle896,...]
    sessions: tuple[SessionMetrics897,...]
    supplied: int
    filled: int
    outstanding: int
    cash_delta: Fraction

    @property
    def decision(self) -> str:
        return "NO_TRADE"

    @property
    def actual_exchange_priority_verified(self) -> bool:
        return False

    @property
    def portfolio_cash_or_settlement_verified(self) -> bool:
        return False


def shared_sessions898(replay: Replay895) -> SharedSessions898:
    orders = lifecycle896(replay)
    sessions = metrics897(replay)
    filled = sum(o.state.filled for o in orders)
    outstanding = sum(o.state.remaining for o in orders)
    requested = sum(c.order.shares for c in replay.study.orders.contenders)
    if requested!=filled+outstanding or filled!=sum(s.used for s in sessions):
        raise ValueError("MST_898_GLOBAL_CONSERVATION")
    return SharedSessions898(_digest849(asdict(replay)),orders,sessions,
        sum(s.supplied for s in sessions),filled,outstanding,
        sum((s.cash_delta for s in sessions),Fraction(0)))
