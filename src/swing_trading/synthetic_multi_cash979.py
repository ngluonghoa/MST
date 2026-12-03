"""Synthetic multi-instrument constrained liquidation and cash; no trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_budget969 import MultiTrace976, metrics977
from .synthetic_constrained_cash929 import CashEvidence930
from .synthetic_shared_budget899 import states906


@dataclass(frozen=True)
class MultiCash979:
    buys: MultiTrace976
    books: tuple[CashEvidence930, ...]
    cutoff: datetime

    def __post_init__(self) -> None:
        metrics977(self.buys)
        if type(self.books) is not tuple or len(self.books) != len(self.buys.plan.books):
            raise ValueError("MST_979_EXACT_BOOK_INVENTORY")
        for book, budget in zip(self.books, self.buys.plan.books):
            if type(book) is not CashEvidence930:
                raise ValueError("MST_979_EXACT_CASH_EVIDENCE")
            book.__post_init__()
            trace = book.replay.plan.buys
            if trace.budget != budget or trace.states != states906(budget) or book.cutoff != self.cutoff:
                raise ValueError("MST_979_EXACT_BUY_BINDING_CUTOFF")

def validate980(plan: MultiCash979) -> None:
    if type(plan) is not MultiCash979:
        raise ValueError("MST_980_EXACT_PLAN")
    plan.__post_init__()
    studies = tuple(s for book in plan.books for s in
                    (book.replay.plan.buys.budget.replay.study, book.replay.plan.sells))
    orders = tuple(c.order.order_id for s in studies for c in s.orders.contenders)
    alerts = tuple(c.order.alert_id for s in studies for c in s.orders.contenders)
    quotes = tuple(q.observation_id for s in studies for p in s.orders.calendar.pools
                   for q in p.evidence.observations)
    if any(len(x) != len(set(x)) for x in (orders, alerts, quotes)):
        raise ValueError("MST_980_REUSED_GLOBAL_ID")

from .synthetic_constrained_cash929 import Event931, events931


@dataclass(frozen=True)
class MultiSaleEvent981:
    book: int
    ordinal: int
    event: Event931


def events981(plan: MultiCash979) -> tuple[MultiSaleEvent981, ...]:
    validate980(plan)
    rows = tuple(MultiSaleEvent981(i,j,e) for i,b in enumerate(plan.books) for j,e in enumerate(events931(b)))
    if len(rows) > 8192:
        raise ValueError("MST_981_BOUNDED_EVENTS")
    return tuple(sorted(rows, key=lambda r:(r.event.at,r.event.kind,r.book,r.ordinal)))

@dataclass(frozen=True)
class MultiCashPoint982:
    at: datetime
    cash: Fraction
    receivable: Fraction


def trace982(plan: MultiCash979) -> tuple[MultiCashPoint982, ...]:
    rows = events981(plan)
    cash = metrics977(plan.buys).cash
    pending: dict[tuple[str,str],Fraction] = {}
    receivable = Fraction(0)
    points = [MultiCashPoint982(plan.buys.plan.cutoff,cash,receivable)]
    for row in rows:
        e = row.event
        if e.kind == 0:
            if e.key in pending:
                raise ValueError("MST_982_DUPLICATE_PENDING")
            pending[e.key] = e.proceeds
            receivable += e.proceeds
        else:
            if pending.pop(e.key,None) != e.proceeds:
                raise ValueError("MST_982_EXACT_RECEIPT")
            cash += e.proceeds
            receivable -= e.proceeds
        points.append(MultiCashPoint982(e.at,cash,receivable))
    return tuple(points)

from .replay import require_utc


def _asof983(plan: MultiCash979, at: datetime) -> None:
    require_utc(at)
    if not plan.buys.plan.cutoff <= at <= plan.cutoff:
        raise ValueError("MST_983_EXACT_WINDOW")


def cash983(plan: MultiCash979, at: datetime) -> MultiCashPoint982:
    rows = trace982(plan)
    _asof983(plan,at)
    row = next(r for r in reversed(rows) if r.at <= at)
    return MultiCashPoint982(at,row.cash,row.receivable)

from .synthetic_constrained_cash929 import residual934
from .synthetic_shared_sale909 import Residual916


@dataclass(frozen=True)
class MultiResidual984:
    instrument: str
    venue: str
    lots: tuple[Residual916, ...]


def residual984(plan: MultiCash979, at: datetime) -> tuple[MultiResidual984, ...]:
    validate980(plan)
    _asof983(plan,at)
    rows = []
    for book in plan.books:
        pool = book.replay.plan.sells.orders.calendar.pools[0]
        rows.append(MultiResidual984(pool.instrument,pool.evidence.session.venue,residual934(book,at)))
    return tuple(rows)

from .synthetic_constrained_cash929 import equity935


@dataclass(frozen=True)
class MultiEquity985:
    at: datetime
    cash: Fraction
    receivable: Fraction
    shares: int
    basis: Fraction
    realized_pnl: Fraction
    equity: Fraction


def equity985(plan: MultiCash979, at: datetime) -> MultiEquity985:
    cash = cash983(plan,at)
    rows = tuple(equity935(b,at) for b in plan.books)
    pnl = sum((r.realized_pnl for r in rows),Fraction(0))
    basis = sum((r.residual_cost for r in rows),Fraction(0))
    equity = cash.cash + cash.receivable + basis
    if equity != plan.buys.plan.config.initial_cash + pnl:
        raise ValueError("MST_985_SHARED_COST_EQUITY")
    return MultiEquity985(at,cash.cash,cash.receivable,sum(r.remaining_shares for r in rows),basis,pnl,equity)

def cost_curve986(plan: MultiCash979) -> tuple[MultiEquity985, ...]:
    events = events981(plan)
    times = {plan.buys.plan.cutoff,plan.cutoff,*(r.event.at for r in events)}
    return tuple(equity985(plan,t) for t in sorted(times))

from .synthetic_constrained_cash929 import reconcile937


def reconcile987(plan: MultiCash979) -> MultiEquity985:
    row = equity985(plan,plan.cutoff)
    local = tuple(reconcile937(b) for b in plan.books)
    config = plan.buys.plan.config
    cash = sum((r.cash for r in local),Fraction(0)) - (len(local)-1)*config.initial_cash
    expected = (cash,sum(r.receivable for r in local),sum(r.remaining_shares for r in local),
                sum(r.residual_cost for r in local),sum(r.realized_pnl for r in local))
    if (row.cash,row.receivable,row.shares,row.basis,row.realized_pnl) != expected:
        raise ValueError("MST_987_EXACT_FINAL_RECONCILIATION")
    return row

from dataclasses import asdict
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class MultiCashReport988:
    digest: str
    final: MultiEquity985
    curve: tuple[MultiEquity985, ...]
    decision: str = "NO_TRADE"
    real_settlement_verified: bool = False
    historical_performance_verified: bool = False


def report988(plan: MultiCash979) -> MultiCashReport988:
    final = reconcile987(plan)
    curve = cost_curve986(plan)
    if curve[-1] != final:
        raise ValueError("MST_988_EXACT_FINAL_CURVE")
    return MultiCashReport988(_digest849(asdict(plan)),final,curve)
