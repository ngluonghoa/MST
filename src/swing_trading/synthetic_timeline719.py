"""§719–728 causal synthetic portfolio timeline; no real market or trade authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import Terminal666
from .synthetic_portfolio669 import (
    PortfolioConfig671, PortfolioState674, BuyRisk670, BuyProof669,
    initial_portfolio674, reserve_order675, apply_buy676, release_order677, _encode678,
)
from .synthetic_portfolio_sales679 import (
    PortfolioLiquidation685, SaleRecord682, CashReceipt684,
    initial_liquidation685, apply_sale686, settle_cash687,
)
from .synthetic_portfolio_actions689 import ActionState693, DividendState694, Mark695, EquityPoint697


@dataclass(frozen=True)
class Reserve719:
    risk: BuyRisk670

    def __post_init__(self) -> None:
        if type(self.risk) is not BuyRisk670:
            raise ValueError("MST_719_EXACT_RISK")
        self.risk.__post_init__()

    def apply(self, state: PortfolioState674) -> PortfolioState674:
        if type(state) is not PortfolioState674:
            raise ValueError("MST_719_BUY_PHASE_REQUIRED")
        return reserve_order675(state,self.risk)


@dataclass(frozen=True)
class Buy720:
    proof: BuyProof669

    def __post_init__(self) -> None:
        if type(self.proof) is not BuyProof669:
            raise ValueError("MST_720_EXACT_BUY_PROOF")
        self.proof.__post_init__()

    def apply(self, state: PortfolioState674) -> PortfolioState674:
        if type(state) is not PortfolioState674:
            raise ValueError("MST_720_BUY_PHASE_REQUIRED")
        return apply_buy676(state,self.proof)


@dataclass(frozen=True)
class Release721:
    order_id: str
    cutoff: datetime
    terminal: Terminal666 | None = None

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.order_id) is not str or not self.order_id.strip():
            raise ValueError("MST_721_EXACT_ORDER_ID")
        if self.terminal is not None:
            if type(self.terminal) is not Terminal666:
                raise ValueError("MST_721_TYPED_TERMINAL")
            self.terminal.__post_init__()

    def apply(self, state: PortfolioState674) -> PortfolioState674:
        if type(state) is not PortfolioState674:
            raise ValueError("MST_721_BUY_PHASE_REQUIRED")
        return release_order677(state,self.order_id,self.cutoff,terminal=self.terminal)


@dataclass(frozen=True)
class Freeze722:
    cutoff: datetime

    def __post_init__(self) -> None:
        require_utc(self.cutoff)

    def apply(self, state: PortfolioState674) -> PortfolioLiquidation685:
        if type(state) is not PortfolioState674 or self.cutoff < state.as_of:
            raise ValueError("MST_722_EXACT_CAUSAL_BUY_FREEZE")
        return initial_liquidation685(replace(state,as_of=self.cutoff))


@dataclass(frozen=True)
class Sell723:
    record: SaleRecord682

    def __post_init__(self) -> None:
        if type(self.record) is not SaleRecord682:
            raise ValueError("MST_723_EXACT_SALE")
        self.record.proof.__post_init__()
        self.record.__post_init__()

    def apply(self, state: PortfolioLiquidation685) -> PortfolioLiquidation685:
        if type(state) is not PortfolioLiquidation685:
            raise ValueError("MST_723_LIQUIDATION_PHASE_REQUIRED")
        return apply_sale686(state,self.record)


@dataclass(frozen=True)
class Settle724:
    receipt: CashReceipt684

    def __post_init__(self) -> None:
        if type(self.receipt) is not CashReceipt684:
            raise ValueError("MST_724_EXACT_CASH_RECEIPT")
        self.receipt.terms.__post_init__()
        self.receipt.__post_init__()

    def apply(self, state: PortfolioLiquidation685) -> PortfolioLiquidation685:
        if type(state) is not PortfolioLiquidation685:
            raise ValueError("MST_724_LIQUIDATION_PHASE_REQUIRED")
        return settle_cash687(state,self.receipt)


TimelineEvent725 = Reserve719 | Buy720 | Release721 | Freeze722 | Sell723 | Settle724
TimelineState725 = PortfolioState674 | PortfolioLiquidation685


def _step725(state: TimelineState725, event: TimelineEvent725) -> TimelineState725:
    if isinstance(event,(Reserve719,Buy720,Release721,Freeze722)):
        if type(state) is not PortfolioState674:
            raise ValueError("MST_725_BUY_PHASE_CLOSED")
        return event.apply(state)
    if isinstance(event,(Sell723,Settle724)):
        if type(state) is not PortfolioLiquidation685:
            raise ValueError("MST_725_LIQUIDATION_PHASE_NOT_STARTED")
        return event.apply(state)
    raise ValueError("MST_725_EXACT_EVENT")


@dataclass(frozen=True)
class Timeline725:
    config: PortfolioConfig671
    events: tuple[TimelineEvent725, ...]

    def __post_init__(self) -> None:
        if type(self.config) is not PortfolioConfig671:
            raise ValueError("MST_725_EXACT_INITIAL_CONFIG")
        self.config.__post_init__()
        if type(self.events) is not tuple or len(self.events) > 4096:
            raise ValueError("MST_725_BOUNDED_EVENT_HISTORY")
        self.states()

    def states(self) -> tuple[TimelineState725, ...]:
        state: TimelineState725 = initial_portfolio674(self.config)
        states = [state]
        for event in self.events:
            if type(event) not in (Reserve719,Buy720,Release721,Freeze722,Sell723,Settle724):
                raise ValueError("MST_725_TYPED_EVENT")
            event.__post_init__()
            new = _step725(state,event)
            if new.as_of < state.as_of:
                raise ValueError("MST_725_NONDECREASING_CAUSAL_CLOCK")
            states.append(new)
            state = new
        return tuple(states)


@dataclass(frozen=True)
class SnapshotMarks726:
    ordinal: int
    marks: tuple[Mark695, ...]
    max_age_seconds: int

    def __post_init__(self) -> None:
        if type(self.ordinal) is not int or self.ordinal < 0:
            raise ValueError("MST_726_EXPLICIT_TRANSITION_ORDINAL")
        if type(self.marks) is not tuple or len(self.marks) > 4096:
            raise ValueError("MST_726_BOUNDED_MARKS")
        if any(type(m) is not Mark695 for m in self.marks):
            raise ValueError("MST_726_EXACT_MARKS")
        if type(self.max_age_seconds) is not int or not 0 <= self.max_age_seconds <= 31622400:
            raise ValueError("MST_726_EXPLICIT_FRESHNESS")


def equity_at726(state: TimelineState725, evidence: SnapshotMarks726) -> EquityPoint697:
    if type(evidence) is not SnapshotMarks726:
        raise ValueError("MST_726_EXACT_MARK_EVIDENCE")
    evidence.__post_init__()
    if type(state) is PortfolioState674:
        liquidation = initial_liquidation685(state)
    elif type(state) is PortfolioLiquidation685:
        liquidation = state
    else:
        raise ValueError("MST_726_EXACT_REPLAY_STATE")
    return EquityPoint697(DividendState694(ActionState693(liquidation)),
                         evidence.marks,state.as_of,evidence.max_age_seconds)


@dataclass(frozen=True)
class TimelineCurve727:
    timeline: Timeline725
    observations: tuple[SnapshotMarks726, ...]

    def __post_init__(self) -> None:
        if type(self.timeline) is not Timeline725:
            raise ValueError("MST_727_EXACT_TIMELINE")
        if type(self.observations) is not tuple or len(self.observations) != len(self.timeline.events)+1:
            raise ValueError("MST_727_COMPLETE_TRANSITION_MARKS")
        self.points()

    def points(self) -> tuple[EquityPoint697, ...]:
        result = []
        for index,(state,obs) in enumerate(zip(self.timeline.states(),self.observations)):
            if type(obs) is not SnapshotMarks726 or obs.ordinal != index:
                raise ValueError("MST_727_EXACT_TRANSITION_ORDINAL")
            result.append(equity_at726(state,obs))
        return tuple(result)


@dataclass(frozen=True)
class TimelineReport728:
    points: int
    initial_equity: Fraction
    final_equity: Fraction
    peak_equity: Fraction
    max_drawdown: Fraction
    digest: str
    scope: str = "SYNTHETIC_BUY_THEN_LIQUIDATION_TRANSITION_MARKS_ONLY"
    validated_backtest: bool = False
    decision: str = "NO_TRADE"


def timeline_report728(curve: TimelineCurve727) -> TimelineReport728:
    if type(curve) is not TimelineCurve727:
        raise ValueError("MST_728_EXACT_CURVE")
    curve.__post_init__()
    values = tuple(p.equity for p in curve.points())
    if values[0] != curve.timeline.config.initial_cash or any(v < 0 for v in values):
        raise ValueError("MST_728_EXACT_NONNEGATIVE_EQUITY_PATH")
    peak, drawdown = values[0], Fraction(0)
    for value in values:
        peak = max(peak,value)
        drawdown = max(drawdown,(peak-value)/peak)
    encoded = json.dumps(asdict(curve),default=_encode678,sort_keys=True,separators=(",",":"))
    return TimelineReport728(len(values),values[0],values[-1],peak,drawdown,
                             sha256(encoded.encode("utf-8")).hexdigest())
