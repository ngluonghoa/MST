"""§709–718 synthetic experiment evidence; no historical or trading authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from random import Random
from .replay import require_utc
from .synthetic_execution659 import OrderIntent660, SimulatedFill665, Terminal666, Lifecycle666, OrderState666, reconcile_order666, _identifier
from .synthetic_portfolio669 import _encode678
from .synthetic_portfolio_metrics699 import MetricScope699, closed_lots701, outcome_distribution702, outcome_quality703, holding_duration704, turnover705, nominal_wilson708, FillRates707, OutcomeQuality703, OutcomeDistribution702, HoldingDuration704, Turnover705
from .synthetic_portfolio_actions689 import EquityPoint697, drawdown_report698, DrawdownReport698
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class SubmissionInventory709:
    scope: MetricScope699
    revision: str
    orders: tuple[OrderIntent660, ...]
    complete_fixture_inventory: bool

    def __post_init__(self) -> None:
        if type(self.scope) is not MetricScope699 or not _identifier(self.revision):
            raise ValueError("MST_709_EXACT_SUBMISSION_SCOPE")
        if self.complete_fixture_inventory is not True:
            raise ValueError("MST_709_EXPLICIT_COMPLETE_FIXTURE_INVENTORY")
        if type(self.orders) is not tuple or len(self.orders) > 8192:
            raise ValueError("MST_709_BOUNDED_ORDERS")
        _validate_orders709(self)


def _validate_orders709(inventory: SubmissionInventory709) -> None:
    ids: set[str] = set()
    alerts: set[str] = set()
    config = inventory.scope.state.base.config
    for o in inventory.orders:
        if type(o) is not OrderIntent660:
            raise ValueError("MST_709_TYPED_ORDER")
        o.__post_init__()
        if o.order_id in ids or o.alert_id in alerts:
            raise ValueError("MST_709_DUPLICATE_ORDER_OR_ALERT")
        if o.plan.strategy is not config.strategy:
            raise ValueError("MST_709_EXACT_STRATEGY")
        if not config.frozen_utc <= o.submitted_utc <= inventory.scope.cutoff:
            raise ValueError("MST_709_CAUSAL_SUBMISSION")
        ids.add(o.order_id)
        alerts.add(o.alert_id)


@dataclass(frozen=True)
class OrderHistory710:
    order: OrderIntent660
    fills: tuple[SimulatedFill665, ...]
    terminal: Terminal666 | None
    cutoff: datetime

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.order) is not OrderIntent660:
            raise ValueError("MST_710_EXACT_HISTORY_ORDER")
        self.order.__post_init__()
        if self.terminal is not None:
            if type(self.terminal) is not Terminal666:
                raise ValueError("MST_710_TYPED_TERMINAL")
            self.terminal.__post_init__()
        reconcile_order666(self.order,self.fills,self.cutoff,terminal=self.terminal)

    @property
    def result(self) -> OrderState666:
        return reconcile_order666(self.order,self.fills,self.cutoff,terminal=self.terminal)


@dataclass(frozen=True)
class OrderBook711:
    submissions: SubmissionInventory709
    histories: tuple[OrderHistory710, ...]

    def __post_init__(self) -> None:
        if type(self.submissions) is not SubmissionInventory709:
            raise ValueError("MST_711_EXACT_SUBMISSIONS")
        self.submissions.__post_init__()
        if type(self.histories) is not tuple or len(self.histories) > 8192:
            raise ValueError("MST_711_BOUNDED_HISTORY")
        _history_inventory711(self)


def _history_inventory711(book: OrderBook711) -> None:
    expected = {o.order_id:o for o in book.submissions.orders}
    seen: set[str] = set()
    fills: set[str] = set()
    for h in book.histories:
        if type(h) is not OrderHistory710:
            raise ValueError("MST_711_TYPED_HISTORY")
        h.__post_init__()
        key = h.order.order_id
        if key in seen or expected.get(key) != h.order or h.cutoff != book.submissions.scope.cutoff:
            raise ValueError("MST_711_EXACT_ORDER_AND_CUTOFF")
        seen.add(key)
        for f in h.fills:
            if f.observation_id in fills:
                raise ValueError("MST_711_REUSED_FILL_OBSERVATION")
            fills.add(f.observation_id)
    if seen != set(expected):
        raise ValueError("MST_711_MISSING_ORDER_HISTORY")


def _portfolio_fills712(book: OrderBook711) -> dict[str, SimulatedFill665]:
    s = book.submissions.scope.state
    fills = tuple(l.proof.fill for l in s.base.lots) + tuple(r.proof.fill for r in s.sales)
    return {f.observation_id:f for f in fills}


def _portfolio_orders712(book: OrderBook711) -> dict[str, OrderIntent660]:
    s = book.submissions.scope.state
    orders = (tuple(l.proof.order for l in s.base.lots)
              + tuple(r.risk.order for r in s.base.reservations)
              + tuple(r.proof.order for r in s.sales))
    return {o.order_id:o for o in orders}


def reconcile_portfolio712(book: OrderBook711) -> None:
    if type(book) is not OrderBook711:
        raise ValueError("MST_712_EXACT_ORDER_BOOK")
    book.__post_init__()
    actual = {f.observation_id:f for h in book.histories for f in h.fills}
    if actual != _portfolio_fills712(book):
        raise ValueError("MST_712_EXACT_PORTFOLIO_FILL_INVENTORY")
    orders = {o.order_id:o for o in book.submissions.orders}
    if any(orders.get(key) != o for key,o in _portfolio_orders712(book).items()):
        raise ValueError("MST_712_EXACT_PORTFOLIO_ORDER")
    base = book.submissions.scope.state.base
    for key,alert in zip(base.order_ids,base.alert_ids):
        o = orders.get(key)
        if o is None or o.alert_id != alert or o.action is not VNAction.BUY:
            raise ValueError("MST_712_MISSING_TRACKED_BUY")


def _check_buy713(book: OrderBook711, h: OrderHistory710) -> None:
    base = book.submissions.scope.state.base
    reservation = next((r for r in base.reservations if r.risk.order.order_id == h.order.order_id),None)
    result = h.result
    active = result.state in (Lifecycle666.OPEN,Lifecycle666.PARTIAL)
    if active:
        if reservation is None or reservation.remaining != result.remaining:
            raise ValueError("MST_713_EXACT_ACTIVE_BUY_RESERVATION")
    elif reservation is not None:
        raise ValueError("MST_713_TERMINAL_BUY_HAS_RESERVATION")
    if h.order.order_id not in base.order_ids:
        if result.filled or result.state is not Lifecycle666.REJECTED:
            raise ValueError("MST_713_UNTRACKED_BUY_REJECTION_ONLY")


@dataclass(frozen=True)
class ReconciledBook713:
    book: OrderBook711

    def __post_init__(self) -> None:
        reconcile_portfolio712(self.book)
        for h in self.book.histories:
            if h.order.action is VNAction.BUY:
                _check_buy713(self.book,h)


@dataclass(frozen=True)
class LifecycleMetrics714:
    open_orders: int
    partial_orders: int
    filled_orders: int
    cancelled_orders: int
    rejected_orders: int
    expired_orders: int
    rates: FillRates707


def lifecycle_metrics714(scope: ReconciledBook713) -> LifecycleMetrics714:
    if type(scope) is not ReconciledBook713:
        raise ValueError("MST_714_EXACT_RECONCILED_BOOK")
    scope.__post_init__()
    histories = scope.book.histories
    states = tuple(h.result for h in histories)
    counts = {s:sum(r.state is s for r in states) for s in Lifecycle666}
    full = sum(r.remaining == 0 for r in states)
    partial = sum(r.filled > 0 and r.remaining > 0 for r in states)
    executed = sum(r.filled for r in states)
    requested = sum(h.order.shares for h in histories)
    n = len(states)
    rates = FillRates707(n,full+partial,full,partial,n-full-partial,requested,executed,
                        Fraction(full+partial,n) if n else None,Fraction(full,n) if n else None,
                        Fraction(executed,requested) if requested else None)
    return LifecycleMetrics714(counts[Lifecycle666.OPEN],counts[Lifecycle666.PARTIAL],
                               counts[Lifecycle666.FILLED],counts[Lifecycle666.CANCELLED],
                               counts[Lifecycle666.REJECTED],counts[Lifecycle666.EXPIRED],rates)


@dataclass(frozen=True)
class OutcomeMoments715:
    count: int
    mean: Fraction | None
    sample_variance: Fraction | None
    minimum: Fraction | None
    maximum: Fraction | None


def outcome_moments715(values: tuple[Fraction, ...]) -> OutcomeMoments715:
    if type(values) is not tuple or len(values) > 4096:
        raise ValueError("MST_715_BOUNDED_OUTCOME_SAMPLE")
    if any(type(v) is not Fraction for v in values):
        raise ValueError("MST_715_EXACT_OUTCOMES")
    n = len(values)
    if not n:
        return OutcomeMoments715(0,None,None,None,None)
    mean = sum(values,Fraction(0))/n
    variance = sum(((v-mean)**2 for v in values),Fraction(0))/(n-1) if n>1 else None
    return OutcomeMoments715(n,mean,variance,min(values),max(values))


def closed_moments715(scope: MetricScope699) -> OutcomeMoments715:
    return outcome_moments715(tuple(l.net_r for l in closed_lots701(scope)))


@dataclass(frozen=True)
class BootstrapPolicy716:
    seed: int
    replicates: int
    assume_iid: bool

    def __post_init__(self) -> None:
        if type(self.seed) is not int or not 0 <= self.seed < 2**64:
            raise ValueError("MST_716_EXPLICIT_SEED")
        if type(self.replicates) is not int or not 200 <= self.replicates <= 2000:
            raise ValueError("MST_716_BOUNDED_REPLICATES")
        if type(self.assume_iid) is not bool:
            raise ValueError("MST_716_EXPLICIT_ASSUMPTION")


def nominal_mean_interval716(values: tuple[Fraction, ...], policy: BootstrapPolicy716) -> tuple[Fraction,Fraction] | None:
    moments = outcome_moments715(values)
    if type(policy) is not BootstrapPolicy716:
        raise ValueError("MST_716_EXACT_POLICY")
    policy.__post_init__()
    if not policy.assume_iid or moments.count < 2:
        return None
    if moments.count * policy.replicates > 1000000:
        raise ValueError("MST_716_BOUNDED_BOOTSTRAP_WORK")
    rng = Random(policy.seed)
    n = moments.count
    means = []
    for _ in range(policy.replicates):
        means.append(sum((values[rng.randrange(n)] for _ in range(n)),Fraction(0))/n)
    means.sort()
    return means[(policy.replicates-1)//40], means[39*(policy.replicates-1)//40]


@dataclass(frozen=True)
class Uncertainty717:
    moments: OutcomeMoments715
    nominal_mean_net_r_interval: tuple[Fraction,Fraction] | None
    nominal_win_rate_interval: tuple[float,float] | None
    nominal_any_fill_interval: tuple[float,float] | None
    policy: BootstrapPolicy716
    assumption_verified: bool = False


def uncertainty717(scope: ReconciledBook713, policy: BootstrapPolicy716) -> Uncertainty717:
    lifecycle = lifecycle_metrics714(scope)
    metrics = scope.book.submissions.scope
    values = tuple(l.net_r for l in closed_lots701(metrics))
    distribution = outcome_distribution702(metrics)
    interval = nominal_mean_interval716(values,policy)
    return Uncertainty717(outcome_moments715(values),interval,
                          nominal_wilson708(distribution.wins,distribution.count,assume_iid=policy.assume_iid),
                          nominal_wilson708(lifecycle.rates.any_fill_orders,lifecycle.rates.tracked_orders,assume_iid=policy.assume_iid),
                          policy)


@dataclass(frozen=True)
class ExperimentReport718:
    lifecycle: LifecycleMetrics714
    distribution: OutcomeDistribution702
    quality: OutcomeQuality703
    duration: HoldingDuration704
    turnover: Turnover705
    uncertainty: Uncertainty717
    post_liquidation_drawdown: DrawdownReport698
    digest: str
    scope: str = "SYNTHETIC_FROZEN_LIQUIDATION_AND_POST_LIQUIDATION_MARKS"
    validated_backtest: bool = False
    decision: str = "NO_TRADE"


def experiment_report718(book: ReconciledBook713, policy: BootstrapPolicy716,
                         points: tuple[EquityPoint697, ...]) -> ExperimentReport718:
    lifecycle = lifecycle_metrics714(book)
    scope = book.book.submissions.scope
    drawdown = drawdown_report698(points)
    if any(p.state.actions.base != scope.state for p in points):
        raise ValueError("MST_718_EXACT_FROZEN_EQUITY_SCOPE")
    uncertainty = uncertainty717(book,policy)
    evidence = {"book":asdict(book),"policy":asdict(policy),"points":[asdict(p) for p in points]}
    encoded = json.dumps(evidence,default=_encode678,sort_keys=True,separators=(",",":"))
    return ExperimentReport718(lifecycle,outcome_distribution702(scope),outcome_quality703(scope),
                               holding_duration704(scope),turnover705(scope),uncertainty,drawdown,
                               sha256(encoded.encode("utf-8")).hexdigest())
