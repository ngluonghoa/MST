"""§789–798 synthetic closed concurrent cycles; no historical or trade authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .synthetic_concurrent_sell769 import ConcurrentRoundTrip777
from .synthetic_experiment709 import SubmissionInventory709
from .synthetic_portfolio_metrics699 import MetricScope699


def submissions789(trip: ConcurrentRoundTrip777) -> SubmissionInventory709:
    if type(trip) is not ConcurrentRoundTrip777:
        raise ValueError("MST_789_EXACT_ROUND_TRIP")
    trip.__post_init__()
    final = trip.sell.final
    scope = MetricScope699(final,"concurrent-cycle",final.as_of)
    orders = (tuple(b.risk.order for b in trip.buy.plan.buys)
              + tuple(r.inventory.schedule.order for r in trip.sell.evidence.plan.results))
    return SubmissionInventory709(scope,"concurrent-submissions",orders,True)

from .synthetic_execution659 import Lifecycle666, OrderState666
from .synthetic_experiment709 import OrderHistory710


def _terminal_history790(history: OrderHistory710, observed: OrderState666) -> OrderHistory710:
    if observed.state in (Lifecycle666.OPEN,Lifecycle666.PARTIAL) or history.result!=observed:
        raise ValueError("MST_790_NO_UNOBSERVED_TERMINAL_TRANSITION")
    return history


def histories790(trip: ConcurrentRoundTrip777) -> tuple[OrderHistory710,...]:
    submissions789(trip)
    cutoff = trip.sell.final.as_of
    buys = tuple(_terminal_history790(OrderHistory710(b.risk.order,tuple(s.fill for s in b.result.steps),
                 b.result.terminal,cutoff),b.result.state) for b in trip.buy.plan.buys)
    sells = tuple(_terminal_history790(OrderHistory710(r.inventory.schedule.order,
                  tuple(s.proof.fill for s in r.records),r.terminal,cutoff),r.order_state)
                  for r in trip.sell.evidence.plan.results)
    return buys+sells

from .synthetic_experiment709 import OrderBook711,ReconciledBook713,lifecycle_metrics714


def reconciled791(trip: ConcurrentRoundTrip777) -> ReconciledBook713:
    return ReconciledBook713(OrderBook711(submissions789(trip),histories790(trip)))

from .synthetic_roundtrip779 import RoundTripMarks781,phase_equity786


@dataclass(frozen=True)
class ClosedConcurrent792:
    evidence: RoundTripMarks781

    def __post_init__(self) -> None:
        if type(self.evidence) is not RoundTripMarks781:
            raise ValueError("MST_792_EXACT_MARKED_ROUND_TRIP")
        trip = self.evidence.trip
        book = reconciled791(trip)
        final = book.book.submissions.scope.state
        if final.held_shares or final.pending_proceeds or final.total_risk or final.base.reservations:
            raise ValueError("MST_792_FULLY_SETTLED_FLAT")
        phase = phase_equity786(self.evidence)
        if phase.liquidation_final!=final.available_cash or phase.initial!=trip.buy.plan.config.initial_cash:
            raise ValueError("MST_792_EXACT_ENDPOINT_EQUITY")

    @property
    def settled_cash(self) -> Fraction:
        return self.evidence.trip.sell.final.available_cash

from dataclasses import replace
from .synthetic_portfolio669 import PortfolioConfig671, _encode678


def funding793(previous: ClosedConcurrent792, config: PortfolioConfig671) -> None:
    if type(previous) is not ClosedConcurrent792 or type(config) is not PortfolioConfig671:
        raise ValueError("MST_793_EXACT_ROLLOVER")
    config.__post_init__()
    old = previous.evidence.trip.buy.plan.config
    if (config.account_id,config.strategy,config.currency_policy,config.unit_multiplier)!=(
            old.account_id,old.strategy,old.currency_policy,old.unit_multiplier):
        raise ValueError("MST_793_ACCOUNT_POLICY")
    if config.frozen_utc<previous.evidence.trip.sell.final.as_of or config.initial_cash!=previous.settled_cash:
        raise ValueError("MST_793_SETTLED_CAUSAL_CAPITAL")


def next_config793(previous: ClosedConcurrent792, at: datetime, *, risk_limit: Fraction,
                   max_instruments: int) -> PortfolioConfig671:
    if type(previous) is not ClosedConcurrent792:
        raise ValueError("MST_793_EXACT_PREVIOUS_CYCLE")
    old = previous.evidence.trip.buy.plan.config
    new = replace(old,frozen_utc=at,initial_cash=previous.settled_cash,
                  risk_limit=risk_limit,max_instruments=max_instruments)
    funding793(previous,new)
    return new

from .synthetic_roundtrip779 import mark_revisions782
from .synthetic_portfolio_actions689 import Mark695


@dataclass(frozen=True)
class CycleIdentity794:
    orders: frozenset[str]
    alerts: frozenset[str]
    observations: frozenset[str]


def identity794(cycle: ClosedConcurrent792) -> CycleIdentity794:
    if type(cycle) is not ClosedConcurrent792:
        raise ValueError("MST_794_EXACT_CYCLE")
    trip = cycle.evidence.trip
    orders = submissions789(trip).orders
    sessions = (tuple(e for b in trip.buy.plan.buys for e in b.result.schedule.sessions)
                +tuple(e for r in trip.sell.evidence.plan.results for e in r.inventory.schedule.sessions))
    return CycleIdentity794(frozenset(o.order_id for o in orders),frozenset(o.alert_id for o in orders),
                            frozenset(q.observation_id for e in sessions for q in e.observations))


def disjoint794(cycles: tuple[ClosedConcurrent792,...]) -> None:
    orders: set[str] = set()
    alerts: set[str] = set()
    observations: set[str] = set()
    revisions: dict[tuple[str,str,str],Mark695] = {}
    for cycle in cycles:
        ids = identity794(cycle)
        if orders & ids.orders or alerts & ids.alerts or observations & ids.observations:
            raise ValueError("MST_794_GLOBAL_ID_REUSE")
        orders.update(ids.orders)
        alerts.update(ids.alerts)
        observations.update(ids.observations)
        for mark in mark_revisions782(cycle.evidence):
            key = mark.instrument_id,mark.venue,mark.revision
            if revisions.setdefault(key,mark)!=mark:
                raise ValueError("MST_794_MARK_REVISION_REWRITE")

@dataclass(frozen=True)
class ConcurrentChain795:
    cycles: tuple[ClosedConcurrent792,...]

    def __post_init__(self) -> None:
        if type(self.cycles) is not tuple or not 1<=len(self.cycles)<=4096:
            raise ValueError("MST_795_BOUNDED_NONEMPTY_CHAIN")
        for cycle in self.cycles:
            if type(cycle) is not ClosedConcurrent792:
                raise ValueError("MST_795_EXACT_CYCLE")
            cycle.__post_init__()
        disjoint794(self.cycles)
        for a,b in zip(self.cycles,self.cycles[1:]):
            funding793(a,b.evidence.trip.buy.plan.config)

    @property
    def initial_cash(self) -> Fraction:
        return self.cycles[0].evidence.trip.buy.plan.config.initial_cash

    @property
    def final_cash(self) -> Fraction:
        return self.cycles[-1].settled_cash

from .synthetic_cycles749 import ChainCash753,ChainOutcomes754
from .synthetic_portfolio_metrics699 import closed_lots701


@dataclass(frozen=True)
class ChainRealized796:
    cash: ChainCash753
    outcomes: ChainOutcomes754


def realized796(chain: ConcurrentChain795) -> ChainRealized796:
    if type(chain) is not ConcurrentChain795:
        raise ValueError("MST_796_EXACT_CHAIN")
    chain.__post_init__()
    lots = tuple(l for c in chain.cycles for l in closed_lots701(submissions789(c.evidence.trip).scope))
    pnl = sum((l.net_pnl for l in lots),Fraction(0))
    if chain.final_cash-chain.initial_cash!=pnl:
        raise ValueError("MST_796_POOLED_CASH_CONSERVATION")
    gains = sum((l.net_pnl for l in lots if l.net_pnl>0),Fraction(0))
    losses = sum((-l.net_pnl for l in lots if l.net_pnl<0),Fraction(0))
    n = len(lots)
    outcomes = ChainOutcomes754(n,sum(l.net_pnl>0 for l in lots),sum(l.net_pnl<0 for l in lots),
                                sum(l.net_pnl==0 for l in lots),
                                sum((l.net_r for l in lots),Fraction(0))/n if n else None,
                                gains/losses if losses else None)
    return ChainRealized796(ChainCash753(chain.initial_cash,chain.final_cash,pnl,pnl/chain.initial_cash),outcomes)

from .synthetic_cycles749 import ChainFill756,ChainTurnover755
from .synthetic_portfolio_metrics699 import turnover705


@dataclass(frozen=True)
class ChainExecution797:
    fills: ChainFill756
    turnover: ChainTurnover755


def execution797(chain: ConcurrentChain795) -> ChainExecution797:
    if type(chain) is not ConcurrentChain795:
        raise ValueError("MST_797_EXACT_CHAIN")
    chain.__post_init__()
    books = tuple(reconciled791(c.evidence.trip) for c in chain.cycles)
    rates = tuple(lifecycle_metrics714(b).rates for b in books)
    n = sum(r.tracked_orders for r in rates)
    any_fill,full = sum(r.any_fill_orders for r in rates),sum(r.fully_filled_orders for r in rates)
    requested,executed = sum(r.requested_shares for r in rates),sum(r.executed_shares for r in rates)
    fills = ChainFill756(n,any_fill,full,requested,executed,Fraction(any_fill,n) if n else None,
                        Fraction(full,n) if n else None,Fraction(executed,requested) if requested else None)
    values = tuple(turnover705(b.book.submissions.scope) for b in books)
    buy = sum((v.gross_buy_notional for v in values),Fraction(0))
    sell = sum((v.gross_sell_notional for v in values),Fraction(0))
    return ChainExecution797(fills,ChainTurnover755(buy,sell,chain.initial_cash,(buy+sell)/chain.initial_cash))

from .synthetic_roundtrip779 import equity_rows783,TransitionDrawdown785


@dataclass(frozen=True)
class ChainEquity798:
    points: int
    drawdown: TransitionDrawdown785
    min_available_cash: Fraction
    max_total_risk: Fraction


def equity798(chain: ConcurrentChain795) -> ChainEquity798:
    if type(chain) is not ConcurrentChain795:
        raise ValueError("MST_798_EXACT_CHAIN")
    chain.__post_init__()
    rows = tuple(row for c in chain.cycles for row in equity_rows783(c.evidence))
    high,peak_i = rows[0].equity,0
    maximum,start,end = Fraction(0),0,0
    for i,r in enumerate(rows):
        if r.equity>high:
            high,peak_i = r.equity,i
        loss = (high-r.equity)/high
        if loss>maximum:
            maximum,start,end = loss,peak_i,i
    return ChainEquity798(len(rows),TransitionDrawdown785(high,maximum,start,end),
                          min(r.available_cash for r in rows),max(r.total_risk for r in rows))


@dataclass(frozen=True)
class ConcurrentChainReport798:
    cycles: int
    realized: ChainRealized796
    execution: ChainExecution797
    equity: ChainEquity798
    digest: str
    scope: str = "SEQUENTIAL_SETTLED_SYNTHETIC_CONCURRENT_CYCLES"
    decision: str = "NO_TRADE"
    validated_backtest: bool = False


def chain_report798(chain: ConcurrentChain795) -> ConcurrentChainReport798:
    realized = realized796(chain)
    encoded = json.dumps(asdict(chain),default=_encode678,sort_keys=True,separators=(",",":"))
    return ConcurrentChainReport798(len(chain.cycles),realized,execution797(chain),equity798(chain),
                                    sha256(encoded.encode("utf-8")).hexdigest())
