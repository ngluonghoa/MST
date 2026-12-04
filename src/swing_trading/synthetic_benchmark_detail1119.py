"""Synthetic matched execution archive details; no real-market or trade authority."""
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction
import json

from .synthetic_benchmark_bundle1099 import Review1107
from .synthetic_benchmark_cost1079 import FillCost1079
from .vn_backtest_execution_fixture import VNAction

Key1119 = tuple[str,int,str,str]


def _scope1119(arm: str, cycle: int) -> None:
    if arm not in ("primary","reference") or type(cycle) is not int or cycle < 0:
        raise ValueError("MST_1119_ARM_CYCLE")


@dataclass(frozen=True)
class FillRecord1119:
    arm: str
    cycle: int
    cost: FillCost1079

    def __post_init__(self) -> None:
        _scope1119(self.arm,self.cycle)
        if type(self.cost) is not FillCost1079:
            raise ValueError("MST_1119_TYPED_COST")
        c = self.cost
        if any(type(v) is not Fraction or v < 0 for v in (c.gross,c.commission,c.tax,c.slippage)):
            raise ValueError("MST_1119_EXACT_COSTS")
        if c.fill.action is VNAction.BUY:
            expected = -c.gross-c.commission-c.tax-c.slippage
        elif c.fill.action is VNAction.EXIT_LONG_SELL:
            expected = c.gross-c.commission-c.tax-c.slippage
        else:
            raise ValueError("MST_1119_LONG_ONLY")
        if type(c.cash_delta) is not Fraction or c.cash_delta != expected:
            raise ValueError("MST_1119_EXACT_CASH")

    @property
    def key(self) -> Key1119:
        return self.arm,self.cycle,self.cost.fill.order_id,self.cost.fill.observation_id


def fills1119(review: Review1107) -> tuple[FillRecord1119,...]:
    if type(review) is not Review1107 or review.decision != "NO_TRADE" or review.historical_performance_verified is not False:
        raise ValueError("MST_1119_SYNTHETIC_REVIEW")
    paired = review.views.costs.paired
    rows = tuple(FillRecord1119(arm,i,row) for arm,chain in
                 (("primary",paired.primary),("reference",paired.reference))
                 for i,cycle in enumerate(chain.cycles) for row in cycle.rows)
    if len({r.key for r in rows}) != len(rows):
        raise ValueError("MST_1119_UNIQUE_FILL")
    return tuple(sorted(rows,key=lambda r:r.key))

from .synthetic_chain_benchmark1049 import Study1050
from .synthetic_constrained_metrics939 import AllocationOutcome939
from .synthetic_multi_metrics1009 import outcomes1009


@dataclass(frozen=True)
class AllocationRecord1120:
    arm: str
    cycle: int
    instrument: str
    venue: str
    allocation: AllocationOutcome939


def allocations1120(study: Study1050, fills: tuple[FillRecord1119,...]) -> tuple[AllocationRecord1120,...]:
    rows = tuple(AllocationRecord1120(arm,i,b.instrument,b.venue,a)
                 for arm,chain in (("primary",study.primary),("reference",study.reference))
                 for i,cycle in enumerate(chain.cycles) for b in outcomes1009(cycle.plan)
                 for a in b.allocations)
    _allocation_cash1120(rows,fills)
    return rows


def _allocation_cash1120(rows: tuple[AllocationRecord1120,...], fills: tuple[FillRecord1119,...]) -> None:
    by_key = {r.key:r for r in fills}
    totals: dict[Key1119,tuple[int,Fraction]] = {}
    for r in rows:
        a = r.allocation
        for pair,side,cash in ((a.lot_key,VNAction.BUY,a.cost),(a.sale_key,VNAction.EXIT_LONG_SELL,a.proceeds)):
            key = (r.arm,r.cycle,*pair)
            f = by_key.get(key)
            if f is None or f.cost.fill.action is not side or (f.cost.fill.instrument_id,f.cost.fill.venue)!=(r.instrument,r.venue):
                raise ValueError("MST_1120_EXACT_ALLOCATION_FILL")
            shares,amount = totals.get(key,(0,Fraction(0)))
            totals[key] = shares+a.shares,amount+cash
    for key,f in by_key.items():
        expected = (f.cost.fill.shares,-f.cost.cash_delta if f.cost.fill.action is VNAction.BUY else f.cost.cash_delta)
        if totals.get(key)!=expected:
            raise ValueError("MST_1120_EXACT_LOT_CASH_AND_SHARES")

from .synthetic_execution659 import (OrderIntent660, OrderState666, Terminal666,
                                     SimulatedFill665, Lifecycle666, reconcile_order666)
from .synthetic_shared_sessions889 import Study892, Lifecycle896, lifecycle896
from .synthetic_settled919 import Order926, orders926


@dataclass(frozen=True)
class OrderRecord1121:
    arm: str
    cycle: int
    cutoff: datetime
    order: OrderIntent660
    state: OrderState666
    terminal: Terminal666 | None
    fills: tuple[SimulatedFill665,...]

    def __post_init__(self) -> None:
        _scope1119(self.arm,self.cycle)
        if reconcile_order666(self.order,self.fills,self.cutoff,terminal=self.terminal)!=self.state:
            raise ValueError("MST_1121_EXACT_LIFECYCLE")
        if self.state.state in (Lifecycle666.OPEN,Lifecycle666.PARTIAL):
            raise ValueError("MST_1121_SETTLED_TERMINAL_ONLY")


def _orders1121(arm: str, cycle: int, study: Study892,
                results: tuple[Lifecycle896,...] | tuple[Order926,...]) -> tuple[OrderRecord1121,...]:
    orders = {c.order.order_id:c.order for c in study.orders.contenders}
    terminals = {t.order_id:t for t in study.terminals}
    if set(orders)!={r.order_id for r in results} or len(orders)!=len(results):
        raise ValueError("MST_1121_EXACT_ORDER_INVENTORY")
    return tuple(OrderRecord1121(arm,cycle,study.orders.calendar.cutoff,orders[r.order_id],
                                r.state,terminals.get(r.order_id),r.fills) for r in results)


def orders1121(study: Study1050) -> tuple[OrderRecord1121,...]:
    rows: list[OrderRecord1121] = []
    for arm,chain in (("primary",study.primary),("reference",study.reference)):
        for i,cycle in enumerate(chain.cycles):
            for book in cycle.plan.books:
                buy = book.replay.plan.buys.budget.replay
                rows.extend(_orders1121(arm,i,buy.study,lifecycle896(buy)))
                rows.extend(_orders1121(arm,i,book.replay.plan.sells,orders926(book.replay)))
    if len({(r.arm,r.order.order_id) for r in rows})!=len(rows):
        raise ValueError("MST_1121_UNIQUE_ORDER")
    return tuple(rows)

@dataclass(frozen=True)
class NonFill1122:
    arm: str
    cycle: int
    order_id: str
    requested: int
    filled: int
    remaining: int
    disposition: Lifecycle666
    reason: str | None
    reason_scope: str


def nonfills1122(orders: tuple[OrderRecord1121,...]) -> tuple[NonFill1122,...]:
    return tuple(NonFill1122(r.arm,r.cycle,r.order.order_id,r.order.shares,r.state.filled,
                            r.state.remaining,r.state.state,r.terminal.reason if r.terminal else None,
                            "EXPLICIT_TERMINAL" if r.terminal else "EXPIRED_CAUSE_NOT_ATTRIBUTED")
                 for r in orders if r.state.remaining)

from .synthetic_execution659 import Liquidity663
from .synthetic_shared_sessions889 import Replay895


@dataclass(frozen=True)
class QuoteRecord1123:
    arm: str
    cycle: int
    quote: Liquidity663
    fills: tuple[SimulatedFill665,...]
    unused: int
    remaining: tuple[tuple[str,int],...]
    settled_before: int | None = None
    eligible_remaining: int | None = None

    def __post_init__(self) -> None:
        _scope1119(self.arm,self.cycle)
        self.quote.__post_init__()
        if any((f.observation_id,f.action,f.instrument_id,f.venue)!=(self.quote.observation_id,self.quote.action,self.quote.instrument_id,self.quote.venue) for f in self.fills):
            raise ValueError("MST_1123_EXACT_QUOTE_FILL")
        if type(self.unused) is not int or self.unused<0 or sum(f.shares for f in self.fills)+self.unused!=self.quote.available_shares:
            raise ValueError("MST_1123_CAPACITY_CONSERVATION")


def buy_quotes1123(arm: str, cycle: int, replay: Replay895) -> tuple[QuoteRecord1123,...]:
    replay.__post_init__()
    quotes = {q.observation_id:q for p in replay.study.orders.calendar.pools for q in p.evidence.observations}
    return tuple(QuoteRecord1123(arm,cycle,quotes[a.observation_id],a.fills,a.unallocated,a.remaining)
                 for t in replay.traces for a in t.allocations)

from .synthetic_settled919 import Replay925


def sell_quotes1124(arm: str, cycle: int, replay: Replay925) -> tuple[QuoteRecord1123,...]:
    replay.__post_init__()
    quotes = {q.observation_id:q for p in replay.plan.sells.orders.calendar.pools for q in p.evidence.observations}
    rows = tuple(QuoteRecord1123(arm,cycle,quotes[q.observation_id],tuple(s.fill for s in q.sales),
                                q.unallocated,(),q.settled_before,q.eligible_remaining) for q in replay.quotes)
    for row in rows:
        _sell_capacity1124(row)
    return rows


def _sell_capacity1124(row: QuoteRecord1123) -> None:
    if row.quote.action is not VNAction.EXIT_LONG_SELL or row.settled_before is None or row.eligible_remaining is None:
        raise ValueError("MST_1124_SELL_CAPACITY_EVIDENCE")
    filled = sum(f.shares for f in row.fills)
    if not 0<=filled<=min(row.settled_before,row.eligible_remaining):
        raise ValueError("MST_1124_SETTLED_ELIGIBLE_CAPACITY")

from .synthetic_constrained_metrics939 import _rates945


@dataclass(frozen=True)
class Detail1125:
    fills: tuple[FillRecord1119,...]
    allocations: tuple[AllocationRecord1120,...]
    orders: tuple[OrderRecord1121,...]
    quotes: tuple[QuoteRecord1123,...]
    nonfills: tuple[NonFill1122,...]


def _quotes1125(study: Study1050) -> tuple[QuoteRecord1123,...]:
    return tuple(row for arm,chain in (("primary",study.primary),("reference",study.reference))
                 for i,cycle in enumerate(chain.cycles) for b in cycle.plan.books
                 for row in buy_quotes1123(arm,i,b.replay.plan.buys.budget.replay)+sell_quotes1124(arm,i,b.replay))


def _reconcile1125(detail: Detail1125, review: Review1107) -> None:
    costs = Counter((r.arm,r.cycle,r.cost.fill) for r in detail.fills)
    orders = Counter((r.arm,r.cycle,f) for r in detail.orders for f in r.fills)
    quotes = Counter((r.arm,r.cycle,f) for r in detail.quotes for f in r.fills)
    if costs!=orders or costs!=quotes:
        raise ValueError("MST_1125_EXACT_FILL_INVENTORIES")
    execution = review.views.execution.execution
    for arm,expected in (("primary",execution.primary),("reference",execution.reference)):
        buy = tuple((r.state.filled,r.state.remaining) for r in detail.orders if r.arm==arm and r.order.action is VNAction.BUY)
        sell = tuple((r.state.filled,r.state.remaining) for r in detail.orders if r.arm==arm and r.order.action is VNAction.EXIT_LONG_SELL)
        if (_rates945(buy),_rates945(sell),_rates945(buy+sell))!=(expected.buy,expected.sell,expected.combined):
            raise ValueError("MST_1125_EXACT_EXECUTION_TOTALS")
    if detail.nonfills!=nonfills1122(detail.orders):
        raise ValueError("MST_1125_EXACT_NONFILL_INVENTORY")


def details1125(study: Study1050, review: Review1107) -> Detail1125:
    fills = fills1119(review)
    orders = orders1121(study)
    detail = Detail1125(fills,allocations1120(study,fills),orders,_quotes1125(study),nonfills1122(orders))
    _reconcile1125(detail,review)
    return detail

from .synthetic_manifest849 import Artifact856, Kind856, _hex849
from .synthetic_portfolio669 import _encode678


def _artifact1126(kind: Kind856, name: str, payload: object) -> Artifact856:
    data = json.dumps(payload,default=_encode678,sort_keys=True,separators=(",",":")).encode("utf-8")
    return Artifact856(kind,name,data)


def _group1126(detail: Detail1125, arm: str, cycle: int, bound_digest: str) -> tuple[Artifact856,...]:
    prefix = f"{arm}-{cycle}"
    header = {"schema":"mst.synthetic.execution.detail.v1","bound_digest":bound_digest,
              "arm":arm,"cycle":cycle,"decision":"NO_TRADE"}
    trades = _artifact1126(Kind856.TRADE,prefix+"-trades",{**header,
                "fills":[asdict(r) for r in detail.fills if (r.arm,r.cycle)==(arm,cycle)],
                "allocations":[asdict(r) for r in detail.allocations if (r.arm,r.cycle)==(arm,cycle)]})
    events = _artifact1126(Kind856.EVENT,prefix+"-execution-events",{**header,
                "orders":[asdict(r) for r in detail.orders if (r.arm,r.cycle)==(arm,cycle)],
                "quotes":[asdict(r) for r in detail.quotes if (r.arm,r.cycle)==(arm,cycle)],
                "event_scope":"SYNTHETIC_EXECUTION_NOT_DETECTOR_EVENTS"})
    residual = [asdict(r) for r in detail.nonfills if (r.arm,r.cycle)==(arm,cycle)]
    if residual:
        return trades,events,_artifact1126(Kind856.NON_FILL,prefix+"-nonfills",{**header,"rows":residual})
    return trades,events


def artifacts1126(detail: Detail1125, bound_digest: str) -> tuple[Artifact856,...]:
    if not _hex849(bound_digest,64):
        raise ValueError("MST_1126_BOUND_DIGEST")
    groups = sorted({(r.arm,r.cycle) for r in detail.orders})
    audit = _artifact1126(Kind856.AUDIT,"execution-detail-scope",{
        "schema":"mst.synthetic.execution.detail.audit.v1","bound_digest":bound_digest,
        "fills":len(detail.fills),"allocations":len(detail.allocations),"orders":len(detail.orders),
        "quotes":len(detail.quotes),"nonfills":len(detail.nonfills),"decision":"NO_TRADE",
        "source_error_scope":"NOT_MODELED_IN_SETTLED_FIXTURE",
        "source_error_free_verified":False,"historical_backtest_run":False,
        "detector_event_archive_verified":False})
    return (audit,)+tuple(a for arm,cycle in groups for a in _group1126(detail,arm,cycle,bound_digest))

from .synthetic_benchmark_archive1109 import ArchiveInput1110, bound1114, audit1116
from .synthetic_manifest849 import Output857


def output1127(archive: ArchiveInput1110, completed_at: datetime) -> Output857:
    bound = bound1114(archive)
    detail = details1125(archive.review.study,bound.review)
    artifacts = (audit1116(bound),)+artifacts1126(detail,bound.digest)
    counts = tuple((kind,sum(a.kind is kind for a in artifacts)) for kind in Kind856)
    return Output857(archive.manifest_input,artifacts,counts,completed_at)

def verify1128(archive: ArchiveInput1110, supplied: Output857) -> Output857:
    if type(supplied) is not Output857:
        raise ValueError("MST_1128_TYPED_DETAILED_OUTPUT")
    supplied.__post_init__()
    if supplied.inputs!=archive.manifest_input:
        raise ValueError("MST_1128_EXACT_INPUT")
    expected = output1127(archive,supplied.completed_at)
    if expected.artifacts!=supplied.artifacts or expected.digest!=supplied.digest:
        raise ValueError("MST_1128_EXACT_DETAILED_REBUILD")
    return expected
