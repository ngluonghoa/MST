"""§749–758 synthetic closed-cycle capital continuity; no historical or trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import PortfolioConfig671, _encode678
from .synthetic_portfolio_sales679 import PortfolioLiquidation685
from .synthetic_portfolio_metrics699 import closed_lots701, turnover705
from .synthetic_experiment709 import ReconciledBook713, lifecycle_metrics714
from .synthetic_timeline719 import Timeline725, TimelineCurve727, timeline_report728


@dataclass(frozen=True)
class ClosedCycle749:
    timeline: Timeline725
    book: ReconciledBook713

    def __post_init__(self) -> None:
        if type(self.timeline) is not Timeline725 or type(self.book) is not ReconciledBook713:
            raise ValueError("MST_749_TYPED_CLOSED_CYCLE")
        self.timeline.__post_init__()
        self.book.__post_init__()
        final = self.timeline.states()[-1]
        if type(final) is not PortfolioLiquidation685 or final != self.book.book.submissions.scope.state:
            raise ValueError("MST_749_EXACT_REPLAYED_LIQUIDATION")
        if final.held_shares or final.base.reservations or final.pending_proceeds or final.total_risk:
            raise ValueError("MST_749_FULLY_SETTLED_FLAT_CYCLE")
        life = lifecycle_metrics714(self.book)
        if life.open_orders or life.partial_orders:
            raise ValueError("MST_749_NO_ACTIVE_ORDERS")

    @property
    def final(self) -> PortfolioLiquidation685:
        return self.book.book.submissions.scope.state

    @property
    def settled_cash(self) -> Fraction:
        return self.final.available_cash


def validate_funding750(previous: ClosedCycle749, config: PortfolioConfig671) -> None:
    if type(previous) is not ClosedCycle749 or type(config) is not PortfolioConfig671:
        raise ValueError("MST_750_TYPED_CAPITAL_ROLLOVER")
    previous.__post_init__()
    config.__post_init__()
    old = previous.timeline.config
    if (config.account_id,config.strategy,config.currency_policy,config.unit_multiplier) != (
            old.account_id,old.strategy,old.currency_policy,old.unit_multiplier):
        raise ValueError("MST_750_EXACT_ACCOUNT_POLICY")
    if config.frozen_utc < previous.final.as_of or config.initial_cash != previous.settled_cash:
        raise ValueError("MST_750_SETTLED_CAUSAL_FUNDING")


def next_config750(previous: ClosedCycle749, at: datetime, *, risk_limit: Fraction,
                   max_instruments: int) -> PortfolioConfig671:
    require_utc(at)
    if type(previous) is not ClosedCycle749:
        raise ValueError("MST_750_EXACT_PREVIOUS_CYCLE")
    old = previous.timeline.config
    config = PortfolioConfig671(old.account_id,old.strategy,old.currency_policy,old.unit_multiplier,
                                at,previous.settled_cash,risk_limit,max_instruments)
    validate_funding750(previous,config)
    return config


@dataclass(frozen=True)
class CycleIdentity751:
    orders: frozenset[str]
    alerts: frozenset[str]
    fills: frozenset[str]


def identity751(cycle: ClosedCycle749) -> CycleIdentity751:
    if type(cycle) is not ClosedCycle749:
        raise ValueError("MST_751_EXACT_CYCLE")
    cycle.__post_init__()
    book = cycle.book.book
    orders = frozenset(o.order_id for o in book.submissions.orders)
    alerts = frozenset(o.alert_id for o in book.submissions.orders)
    fills = frozenset(f.observation_id for h in book.histories for f in h.fills)
    return CycleIdentity751(orders,alerts,fills)


def disjoint751(identities: tuple[CycleIdentity751,...]) -> None:
    if type(identities) is not tuple or len(identities) > 4096:
        raise ValueError("MST_751_BOUNDED_IDENTITIES")
    orders: set[str] = set()
    alerts: set[str] = set()
    fills: set[str] = set()
    for i in identities:
        if type(i) is not CycleIdentity751:
            raise ValueError("MST_751_TYPED_IDENTITY")
        if orders & i.orders or alerts & i.alerts or fills & i.fills:
            raise ValueError("MST_751_REUSED_GLOBAL_IDENTITY")
        orders.update(i.orders)
        alerts.update(i.alerts)
        fills.update(i.fills)


@dataclass(frozen=True)
class CycleChain752:
    cycles: tuple[ClosedCycle749,...]

    def __post_init__(self) -> None:
        if type(self.cycles) is not tuple or not 1 <= len(self.cycles) <= 4096:
            raise ValueError("MST_752_BOUNDED_NONEMPTY_CHAIN")
        disjoint751(tuple(identity751(c) for c in self.cycles))
        for a,b in zip(self.cycles,self.cycles[1:]):
            validate_funding750(a,b.timeline.config)

    @property
    def initial_cash(self) -> Fraction:
        return self.cycles[0].timeline.config.initial_cash

    @property
    def final_cash(self) -> Fraction:
        return self.cycles[-1].settled_cash


@dataclass(frozen=True)
class ChainCash753:
    initial_cash: Fraction
    final_cash: Fraction
    realized_net_pnl: Fraction
    return_on_initial_cash: Fraction


def chain_cash753(chain: CycleChain752) -> ChainCash753:
    if type(chain) is not CycleChain752:
        raise ValueError("MST_753_EXACT_CHAIN")
    chain.__post_init__()
    pnl = sum((s.net_pnl for c in chain.cycles for s in c.final.sales),Fraction(0))
    if chain.final_cash-chain.initial_cash != pnl:
        raise ValueError("MST_753_CASH_CONSERVATION")
    return ChainCash753(chain.initial_cash,chain.final_cash,pnl,pnl/chain.initial_cash)


@dataclass(frozen=True)
class ChainOutcomes754:
    count: int
    wins: int
    losses: int
    flats: int
    expectancy_net_r: Fraction | None
    profit_factor: Fraction | None


def chain_outcomes754(chain: CycleChain752) -> ChainOutcomes754:
    if type(chain) is not CycleChain752:
        raise ValueError("MST_754_EXACT_CHAIN")
    chain.__post_init__()
    lots = tuple(l for c in chain.cycles for l in closed_lots701(c.book.book.submissions.scope))
    gains = sum((l.net_pnl for l in lots if l.net_pnl>0),Fraction(0))
    losses = sum((-l.net_pnl for l in lots if l.net_pnl<0),Fraction(0))
    n = len(lots)
    return ChainOutcomes754(n,sum(l.net_pnl>0 for l in lots),sum(l.net_pnl<0 for l in lots),
                            sum(l.net_pnl==0 for l in lots),
                            sum((l.net_r for l in lots),Fraction(0))/n if n else None,
                            gains/losses if losses else None)


@dataclass(frozen=True)
class ChainTurnover755:
    buy_notional: Fraction
    sell_notional: Fraction
    initial_cash: Fraction
    two_sided_turnover: Fraction


def chain_turnover755(chain: CycleChain752) -> ChainTurnover755:
    if type(chain) is not CycleChain752:
        raise ValueError("MST_755_EXACT_CHAIN")
    chain.__post_init__()
    reports = tuple(turnover705(c.book.book.submissions.scope) for c in chain.cycles)
    buy = sum((r.gross_buy_notional for r in reports),Fraction(0))
    sell = sum((r.gross_sell_notional for r in reports),Fraction(0))
    return ChainTurnover755(buy,sell,chain.initial_cash,(buy+sell)/chain.initial_cash)


@dataclass(frozen=True)
class ChainFill756:
    submitted: int
    any_fill: int
    fully_filled: int
    requested_shares: int
    executed_shares: int
    any_fill_rate: Fraction | None
    full_fill_rate: Fraction | None
    share_fill_rate: Fraction | None


def chain_fill756(chain: CycleChain752) -> ChainFill756:
    if type(chain) is not CycleChain752:
        raise ValueError("MST_756_EXACT_CHAIN")
    chain.__post_init__()
    rates = tuple(lifecycle_metrics714(c.book).rates for c in chain.cycles)
    n = sum(r.tracked_orders for r in rates)
    any_fill = sum(r.any_fill_orders for r in rates)
    full = sum(r.fully_filled_orders for r in rates)
    requested = sum(r.requested_shares for r in rates)
    executed = sum(r.executed_shares for r in rates)
    return ChainFill756(n,any_fill,full,requested,executed,
                        Fraction(any_fill,n) if n else None,
                        Fraction(full,n) if n else None,
                        Fraction(executed,requested) if requested else None)


@dataclass(frozen=True)
class ChainCurve757:
    chain: CycleChain752
    curves: tuple[TimelineCurve727,...]

    def __post_init__(self) -> None:
        if type(self.chain) is not CycleChain752:
            raise ValueError("MST_757_EXACT_CHAIN")
        self.chain.__post_init__()
        if type(self.curves) is not tuple or len(self.curves) != len(self.chain.cycles):
            raise ValueError("MST_757_COMPLETE_CURVES")
        for cycle,curve in zip(self.chain.cycles,self.curves):
            if type(curve) is not TimelineCurve727 or curve.timeline != cycle.timeline:
                raise ValueError("MST_757_EXACT_CYCLE_CURVE")
            report = timeline_report728(curve)
            if report.final_equity != cycle.settled_cash:
                raise ValueError("MST_757_EXACT_SETTLED_EQUITY")

    def values(self) -> tuple[Fraction,...]:
        return tuple(p.equity for c in self.curves for p in c.points())

    @property
    def max_drawdown(self) -> Fraction:
        values = self.values()
        peak, drawdown = values[0], Fraction(0)
        for v in values:
            peak = max(peak,v)
            drawdown = max(drawdown,(peak-v)/peak)
        return drawdown


@dataclass(frozen=True)
class ChainReport758:
    cycles: int
    cash: ChainCash753
    outcomes: ChainOutcomes754
    turnover: ChainTurnover755
    fills: ChainFill756
    max_drawdown: Fraction
    digest: str
    scope: str = "SEQUENTIAL_SETTLED_SYNTHETIC_CYCLES_TRANSITION_MARKS"
    decision: str = "NO_TRADE"
    validated_backtest: bool = False


def chain_report758(curve: ChainCurve757) -> ChainReport758:
    if type(curve) is not ChainCurve757:
        raise ValueError("MST_758_EXACT_CURVE")
    curve.__post_init__()
    chain = curve.chain
    encoded = json.dumps(asdict(curve),default=_encode678,sort_keys=True,separators=(",",":"))
    return ChainReport758(len(chain.cycles),chain_cash753(chain),chain_outcomes754(chain),
                          chain_turnover755(chain),chain_fill756(chain),curve.max_drawdown,
                          sha256(encoded.encode("utf-8")).hexdigest())
