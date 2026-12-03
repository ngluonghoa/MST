"""Synthetic constrained multi-book settled cycles; never account or trading authority."""
from dataclasses import dataclass, replace
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_cash979 import MultiCash979, reconcile987
from .synthetic_multi_budget969 import metrics977
from .synthetic_execution659 import Lifecycle666
from .synthetic_shared_sessions889 import lifecycle896
from .synthetic_settled919 import orders926


@dataclass(frozen=True)
class Closed1029:
    plan: MultiCash979

    def __post_init__(self) -> None:
        final = reconcile987(self.plan)
        if final.shares or final.receivable or final.basis or metrics977(self.plan.buys).reserved:
            raise ValueError("MST_1029_FLAT_SETTLED_ONLY")
        states = tuple(s for b in self.plan.books for s in
                       (*(r.state.state for r in lifecycle896(b.replay.plan.buys.budget.replay)),*(r.state.state for r in orders926(b.replay))))
        if any(s in (Lifecycle666.OPEN,Lifecycle666.PARTIAL) for s in states):
            raise ValueError("MST_1029_TERMINAL_ORDERS")
        if final.cash != final.equity:
            raise ValueError("MST_1029_EXACT_SETTLED_EQUITY")

    @property
    def settled_cash(self) -> Fraction:
        return reconcile987(self.plan).cash

from .synthetic_portfolio669 import PortfolioConfig671


def funding1030(previous: Closed1029, config: PortfolioConfig671) -> None:
    if type(previous) is not Closed1029 or type(config) is not PortfolioConfig671:
        raise ValueError("MST_1030_EXACT_FUNDING")
    previous.__post_init__()
    config.__post_init__()
    old = previous.plan.buys.plan.config
    if (config.account_id,config.strategy,config.currency_policy,config.unit_multiplier) != (
            old.account_id,old.strategy,old.currency_policy,old.unit_multiplier):
        raise ValueError("MST_1030_ACCOUNT_SCOPE")
    if config.frozen_utc < previous.plan.cutoff or config.initial_cash != previous.settled_cash:
        raise ValueError("MST_1030_CAUSAL_SETTLED_CAPITAL")


def next_config1030(previous: Closed1029, at: datetime, *, risk_limit: Fraction,
                    max_instruments: int) -> PortfolioConfig671:
    if type(previous) is not Closed1029:
        raise ValueError("MST_1030_EXACT_CYCLE")
    config = replace(previous.plan.buys.plan.config,frozen_utc=at,initial_cash=previous.settled_cash,
                     risk_limit=risk_limit,max_instruments=max_instruments)
    funding1030(previous,config)
    return config

@dataclass(frozen=True)
class Identity1031:
    orders: frozenset[str]
    alerts: frozenset[str]
    observations: frozenset[str]


def identity1031(cycle: Closed1029) -> Identity1031:
    if type(cycle) is not Closed1029:
        raise ValueError("MST_1031_EXACT_CYCLE")
    cycle.__post_init__()
    studies = tuple(s for b in cycle.plan.books for s in
                    (b.replay.plan.buys.budget.replay.study,b.replay.plan.sells))
    return Identity1031(frozenset(c.order.order_id for s in studies for c in s.orders.contenders),
        frozenset(c.order.alert_id for s in studies for c in s.orders.contenders),
        frozenset(q.observation_id for s in studies for p in s.orders.calendar.pools
                  for q in p.evidence.observations))


def disjoint1031(cycles: tuple[Closed1029,...]) -> None:
    orders: set[str] = set()
    alerts: set[str] = set()
    quotes: set[str] = set()
    for cycle in cycles:
        ids = identity1031(cycle)
        if orders&ids.orders or alerts&ids.alerts or quotes&ids.observations:
            raise ValueError("MST_1031_GLOBAL_ID_REUSE")
        orders.update(ids.orders)
        alerts.update(ids.alerts)
        quotes.update(ids.observations)

@dataclass(frozen=True)
class Chain1032:
    cycles: tuple[Closed1029,...]

    def __post_init__(self) -> None:
        if type(self.cycles) is not tuple or not 1 <= len(self.cycles)<=64:
            raise ValueError("MST_1032_BOUNDED_NONEMPTY_CHAIN")
        disjoint1031(self.cycles)
        for a,b in zip(self.cycles,self.cycles[1:]):
            funding1030(a,b.plan.buys.plan.config)

    @property
    def initial_cash(self) -> Fraction:
        return self.cycles[0].plan.buys.plan.config.initial_cash

    @property
    def final_cash(self) -> Fraction:
        return self.cycles[-1].settled_cash

from .synthetic_multi_metrics1009 import realized1010
from .synthetic_cycles749 import ChainCash753


def cash1033(chain: Chain1032) -> ChainCash753:
    if type(chain) is not Chain1032:
        raise ValueError("MST_1033_EXACT_CHAIN")
    chain.__post_init__()
    pnl = sum((realized1010(c.plan).net_pnl for c in chain.cycles),Fraction(0))
    if chain.final_cash-chain.initial_cash != pnl:
        raise ValueError("MST_1033_EXACT_CUMULATIVE_PNL")
    return ChainCash753(chain.initial_cash,chain.final_cash,pnl,pnl/chain.initial_cash)

from .synthetic_multi_metrics1009 import closed1011
from .synthetic_constrained_metrics939 import _distribution941, _quality942
from .synthetic_portfolio_metrics699 import OutcomeDistribution702, OutcomeQuality703


@dataclass(frozen=True)
class Outcomes1034:
    distribution: OutcomeDistribution702
    quality: OutcomeQuality703


def outcomes1034(chain: Chain1032) -> Outcomes1034:
    if type(chain) is not Chain1032:
        raise ValueError("MST_1034_EXACT_CHAIN")
    chain.__post_init__()
    lots = tuple(l for c in chain.cycles for l in closed1011(c.plan))
    if sum((l.net_pnl for l in lots),Fraction(0)) != chain.final_cash-chain.initial_cash:
        raise ValueError("MST_1034_EXACT_CLOSED_PNL")
    return Outcomes1034(_distribution941(lots),_quality942(lots))

from .synthetic_cycles749 import ChainTurnover755
from .synthetic_multi_metrics1009 import turnover1015


def turnover1035(chain: Chain1032) -> ChainTurnover755:
    if type(chain) is not Chain1032:
        raise ValueError("MST_1035_EXACT_CHAIN")
    chain.__post_init__()
    rows = tuple(turnover1015(c.plan) for c in chain.cycles)
    buy = sum((r.gross_buy_notional for r in rows),Fraction(0))
    sell = sum((r.gross_sell_notional for r in rows),Fraction(0))
    return ChainTurnover755(buy,sell,chain.initial_cash,(buy+sell)/chain.initial_cash)

from .synthetic_constrained_metrics939 import OrderMetrics946, _rates945, _sell_quantities945


def rates1036(chain: Chain1032) -> OrderMetrics946:
    if type(chain) is not Chain1032:
        raise ValueError("MST_1036_EXACT_CHAIN")
    chain.__post_init__()
    books = tuple(b for c in chain.cycles for b in c.plan.books)
    buys = tuple((r.state.filled,r.state.remaining) for b in books
                 for r in lifecycle896(b.replay.plan.buys.budget.replay))
    sells = tuple(q for b in books for q in _sell_quantities945(b.replay))
    return OrderMetrics946(_rates945(buys),_rates945(sells),_rates945(buys+sells))

from .synthetic_constrained_mark949 import Sample954, Equity953, Drawdown956, _revision_inventory955, _drawdown956
from .synthetic_multi_roundtrip999 import MultiRoundtripReport1008, report1008


@dataclass(frozen=True)
class CycleMarks1037:
    buy: tuple[Sample954,...]
    sell: tuple[Sample954,...]
    max_age_seconds: int


@dataclass(frozen=True)
class ChainMarked1037:
    rows: tuple[Equity953,...]
    drawdown: Drawdown956
    reports: tuple[MultiRoundtripReport1008,...]


def marked1037(chain: Chain1032, samples: tuple[CycleMarks1037,...]) -> ChainMarked1037:
    cash1033(chain)
    if type(samples) is not tuple or len(samples)!=len(chain.cycles) or any(type(s) is not CycleMarks1037 for s in samples):
        raise ValueError("MST_1037_EXACT_SAMPLE_INVENTORY")
    reports = tuple(report1008(c.plan,s.buy,s.sell,s.max_age_seconds) for c,s in zip(chain.cycles,samples))
    _revision_inventory955(tuple(p for s in samples for p in s.buy+s.sell))
    rows = tuple(r for report in reports for r in report.rows)
    if any(a.at>b.at for a,b in zip(rows,rows[1:])):
        raise ValueError("MST_1037_EXACT_CYCLE_CLOCK")
    if rows[0].equity!=chain.initial_cash or rows[-1].equity!=chain.final_cash:
        raise ValueError("MST_1037_EXACT_CHAIN_EQUITY")
    return ChainMarked1037(rows,_drawdown956(rows),reports)

from dataclasses import asdict
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class ChainReport1038:
    digest: str
    cash: ChainCash753
    outcomes: Outcomes1034
    turnover: ChainTurnover755
    orders: OrderMetrics946
    marked: ChainMarked1037
    decision: str = "NO_TRADE"
    historical_performance_verified: bool = False
    real_settlement_verified: bool = False


def report1038(chain: Chain1032, samples: tuple[CycleMarks1037,...]) -> ChainReport1038:
    cash = cash1033(chain)
    marked = marked1037(chain,samples)
    digest = _digest849({"chain":asdict(chain),"samples":tuple(asdict(s) for s in samples)})
    return ChainReport1038(digest,cash,outcomes1034(chain),turnover1035(chain),rates1036(chain),marked)
