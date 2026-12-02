"""§699–708 synthetic frozen-liquidation metrics; not validated performance."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from math import sqrt
from .replay import require_utc
from .synthetic_execution659 import OrderIntent660, SimulatedFill665, fill_cash667, _identifier
from .synthetic_portfolio669 import PositionLot673, _encode678
from .synthetic_portfolio_sales679 import PortfolioLiquidation685, SaleRecord682, SaleAllocation680
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class MetricScope699:
    state: PortfolioLiquidation685
    revision: str
    cutoff: datetime
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.state) is not PortfolioLiquidation685 or not _identifier(self.revision):
            raise ValueError("MST_699_EXACT_METRIC_SCOPE")
        if self.synthetic_only is not True or self.cutoff != self.state.as_of:
            raise ValueError("MST_699_FROZEN_SYNTHETIC_CUTOFF")
        self.state.__post_init__()

    @property
    def realized_sale_count(self) -> int:
        return len(self.state.sales)

    @property
    def remaining_shares(self) -> int:
        return self.state.held_shares


@dataclass(frozen=True)
class AllocationOutcome700:
    sale: SaleRecord682
    allocation: SaleAllocation680

    def __post_init__(self) -> None:
        if type(self.sale) is not SaleRecord682 or type(self.allocation) is not SaleAllocation680:
            raise ValueError("MST_700_TYPED_OUTCOME")
        self.sale.__post_init__()
        if self.allocation not in self.sale.allocations:
            raise ValueError("MST_700_EXACT_ALLOCATION")
        if self.sale.proof.fill.event_utc < self.allocation.release.lot.proof.fill.event_utc:
            raise ValueError("MST_700_CAUSAL_HOLDING_TIME")
        if self.allocation.risk <= 0:
            raise ValueError("MST_700_POSITIVE_MODELED_RISK")

    @property
    def proceeds(self) -> Fraction:
        return self.sale.proceeds * Fraction(self.allocation.shares,self.sale.proof.fill.shares)

    @property
    def net_pnl(self) -> Fraction:
        return self.proceeds - self.allocation.cost

    @property
    def holding_seconds(self) -> Fraction:
        duration = self.sale.proof.fill.event_utc - self.allocation.release.lot.proof.fill.event_utc
        return Fraction(duration.days*86400 + duration.seconds) + Fraction(duration.microseconds,1000000)


def allocation_outcomes700(scope: MetricScope699) -> tuple[AllocationOutcome700, ...]:
    if type(scope) is not MetricScope699:
        raise ValueError("MST_700_EXACT_SCOPE")
    return tuple(AllocationOutcome700(s,a) for s in scope.state.sales for a in s.allocations)


@dataclass(frozen=True)
class ClosedLot701:
    lot: PositionLot673
    outcomes: tuple[AllocationOutcome700, ...]

    def __post_init__(self) -> None:
        if type(self.lot) is not PositionLot673 or type(self.outcomes) is not tuple or not self.outcomes:
            raise ValueError("MST_701_TYPED_CLOSED_LOT")
        if any(type(a) is not AllocationOutcome700 or a.allocation.release.lot != self.lot for a in self.outcomes):
            raise ValueError("MST_701_EXACT_ACQUISITION")
        if len({a.sale.proof.fill.observation_id for a in self.outcomes}) != len(self.outcomes):
            raise ValueError("MST_701_DUPLICATE_SALE")
        if sum(a.allocation.shares for a in self.outcomes) != self.lot.proof.fill.shares:
            raise ValueError("MST_701_LOT_NOT_FULLY_CLOSED")

    @property
    def net_pnl(self) -> Fraction:
        return sum((a.net_pnl for a in self.outcomes),Fraction(0))

    @property
    def net_r(self) -> Fraction:
        return self.net_pnl / self.lot.reserved_risk


def closed_lots701(scope: MetricScope699) -> tuple[ClosedLot701, ...]:
    outcomes = allocation_outcomes700(scope)
    grouped: dict[str,list[AllocationOutcome700]] = {}
    for a in outcomes:
        grouped.setdefault(a.allocation.acquisition_id,[]).append(a)
    closed = []
    for lot in scope.state.base.lots:
        matched = tuple(grouped.get(lot.proof.fill.observation_id,[]))
        if sum(a.allocation.shares for a in matched) == lot.proof.fill.shares:
            closed.append(ClosedLot701(lot,matched))
    return tuple(closed)


@dataclass(frozen=True)
class OutcomeDistribution702:
    wins: int
    losses: int
    flats: int

    @property
    def count(self) -> int:
        return self.wins + self.losses + self.flats

    @property
    def win_rate(self) -> Fraction | None:
        return Fraction(self.wins,self.count) if self.count else None


def outcome_distribution702(scope: MetricScope699) -> OutcomeDistribution702:
    values = tuple(l.net_pnl for l in closed_lots701(scope))
    return OutcomeDistribution702(sum(v > 0 for v in values),
                                  sum(v < 0 for v in values),
                                  sum(v == 0 for v in values))


@dataclass(frozen=True)
class OutcomeQuality703:
    closed_count: int
    expectancy_net_r: Fraction | None
    gross_positive_net_pnl: Fraction
    gross_negative_net_pnl_magnitude: Fraction
    profit_factor: Fraction | None


def outcome_quality703(scope: MetricScope699) -> OutcomeQuality703:
    lots = closed_lots701(scope)
    gains = sum((l.net_pnl for l in lots if l.net_pnl > 0),Fraction(0))
    losses = sum((-l.net_pnl for l in lots if l.net_pnl < 0),Fraction(0))
    mean_r = sum((l.net_r for l in lots),Fraction(0))/len(lots) if lots else None
    return OutcomeQuality703(len(lots),mean_r,gains,losses,gains/losses if losses else None)


@dataclass(frozen=True)
class HoldingDuration704:
    realized_shares: int
    remaining_shares: int
    weighted_mean_seconds: Fraction | None
    min_seconds: Fraction | None
    max_seconds: Fraction | None


def holding_duration704(scope: MetricScope699) -> HoldingDuration704:
    outcomes = allocation_outcomes700(scope)
    quantity = sum(a.allocation.shares for a in outcomes)
    if not quantity:
        return HoldingDuration704(0,scope.remaining_shares,None,None,None)
    weighted = sum((a.holding_seconds*a.allocation.shares for a in outcomes),Fraction(0))
    return HoldingDuration704(quantity,scope.remaining_shares,weighted/quantity,
                              min(a.holding_seconds for a in outcomes),
                              max(a.holding_seconds for a in outcomes))


@dataclass(frozen=True)
class Turnover705:
    gross_buy_notional: Fraction
    gross_sell_notional: Fraction
    initial_capital: Fraction
    two_sided_turnover: Fraction


def turnover705(scope: MetricScope699) -> Turnover705:
    if type(scope) is not MetricScope699:
        raise ValueError("MST_705_EXACT_SCOPE")
    state = scope.state
    multiplier = Fraction(state.base.config.unit_multiplier)
    buys = sum((fill_cash667(l.proof.fill,l.proof.terms,l.proof.cutoff).gross
                for l in state.base.lots),Fraction(0))*multiplier
    sells = sum((fill_cash667(s.proof.fill,s.proof.terms,s.proof.cutoff).gross
                 for s in state.sales),Fraction(0))*multiplier
    capital = state.base.config.initial_cash
    return Turnover705(buys,sells,capital,(buys+sells)/capital)


def _tracked706(scope: MetricScope699) -> dict[str, str]:
    state = scope.state
    tracked = dict(zip(state.base.order_ids,state.base.alert_ids))
    for sale in state.sales:
        o = sale.proof.order
        tracked[o.order_id] = o.alert_id
    return tracked


def _known706(scope: MetricScope699) -> tuple[OrderIntent660, ...]:
    state = scope.state
    return (tuple(l.proof.order for l in state.base.lots)
            + tuple(r.risk.order for r in state.base.reservations)
            + tuple(s.proof.order for s in state.sales))


@dataclass(frozen=True)
class TrackedOrders706:
    scope: MetricScope699
    orders: tuple[OrderIntent660, ...]
    inventory_revision: str

    def __post_init__(self) -> None:
        if type(self.scope) is not MetricScope699 or not _identifier(self.inventory_revision):
            raise ValueError("MST_706_EXACT_TRACKED_SCOPE")
        if type(self.orders) is not tuple or len(self.orders) > 8192:
            raise ValueError("MST_706_BOUNDED_ORDER_INVENTORY")
        mapping = _orders706(self)
        if {k:o.alert_id for k,o in mapping.items()} != _tracked706(self.scope):
            raise ValueError("MST_706_MISSING_OR_ORPHAN_TRACKED_ORDER")
        if any(mapping[o.order_id] != o for o in _known706(self.scope)):
            raise ValueError("MST_706_CONFLICTING_ORDER_EVIDENCE")


def _orders706(inventory: TrackedOrders706) -> dict[str, OrderIntent660]:
    mapping: dict[str,OrderIntent660] = {}
    config = inventory.scope.state.base.config
    for o in inventory.orders:
        if type(o) is not OrderIntent660:
            raise ValueError("MST_706_TYPED_ORDER")
        o.__post_init__()
        if o.order_id in mapping or o.plan.strategy is not config.strategy:
            raise ValueError("MST_706_DUPLICATE_OR_STRATEGY_SCOPE")
        if not config.frozen_utc <= o.submitted_utc <= inventory.scope.cutoff:
            raise ValueError("MST_706_CAUSAL_TRACKED_ORDER")
        if o.order_id in inventory.scope.state.base.order_ids and o.action is not VNAction.BUY:
            raise ValueError("MST_706_TRACKED_BUY_SIDE")
        mapping[o.order_id] = o
    return mapping


@dataclass(frozen=True)
class FillRates707:
    tracked_orders: int
    any_fill_orders: int
    fully_filled_orders: int
    partial_orders: int
    zero_fill_orders: int
    requested_shares: int
    executed_shares: int
    any_fill_rate: Fraction | None
    full_fill_rate: Fraction | None
    share_fill_rate: Fraction | None


def _fills707(scope: MetricScope699) -> tuple[SimulatedFill665, ...]:
    return (tuple(l.proof.fill for l in scope.state.base.lots)
            + tuple(s.proof.fill for s in scope.state.sales))


def fill_rates707(inventory: TrackedOrders706) -> FillRates707:
    if type(inventory) is not TrackedOrders706:
        raise ValueError("MST_707_EXACT_TRACKED_INVENTORY")
    inventory.__post_init__()
    quantities: dict[str,int] = {}
    for f in _fills707(inventory.scope):
        quantities[f.order_id] = quantities.get(f.order_id,0) + f.shares
    count = len(inventory.orders)
    full = partial = requested = executed = 0
    for order in inventory.orders:
        filled = quantities.get(order.order_id,0)
        if filled > order.shares:
            raise ValueError("MST_707_ORDER_OVERFILL")
        full += int(filled == order.shares)
        partial += int(0 < filled < order.shares)
        requested += order.shares
        executed += filled
    return FillRates707(count,full+partial,full,partial,count-full-partial,
                        requested,executed,Fraction(full+partial,count) if count else None,
                        Fraction(full,count) if count else None,
                        Fraction(executed,requested) if requested else None)


def nominal_wilson708(successes: int, total: int, *, assume_iid: bool) -> tuple[float,float] | None:
    if type(successes) is not int or type(total) is not int or not 0 <= successes <= total <= 8192:
        raise ValueError("MST_708_BOUNDED_BINOMIAL_COUNTS")
    if type(assume_iid) is not bool:
        raise ValueError("MST_708_EXPLICIT_IID_ASSUMPTION")
    if not assume_iid or not total:
        return None
    z = 1.959963984540054
    p = successes/total
    denominator = 1+z*z/total
    center = (p+z*z/(2*total))/denominator
    margin = z*sqrt(p*(1-p)/total+z*z/(4*total*total))/denominator
    return (0.0 if successes == 0 else max(0.0,center-margin),
            1.0 if successes == total else min(1.0,center+margin))


@dataclass(frozen=True)
class MetricsReport708:
    distribution: OutcomeDistribution702
    quality: OutcomeQuality703
    duration: HoldingDuration704
    turnover: Turnover705
    fill_rates: FillRates707
    nominal_any_fill_interval: tuple[float,float] | None
    iid_assumed_not_verified: bool
    digest: str
    sample_scope: str = "FROZEN_TRACKED_ORDERS_AND_FULLY_CLOSED_ACQUISITION_LOTS"
    decision: str = "NO_TRADE"
    validated_backtest: bool = False


def metrics_report708(inventory: TrackedOrders706, *, assume_iid: bool = False) -> MetricsReport708:
    rates = fill_rates707(inventory)
    scope = inventory.scope
    interval = nominal_wilson708(rates.any_fill_orders,rates.tracked_orders,assume_iid=assume_iid)
    encoded = json.dumps({"inventory":asdict(inventory),"iid_assumed":assume_iid},
                         default=_encode678,sort_keys=True,separators=(",",":"))
    return MetricsReport708(outcome_distribution702(scope),outcome_quality703(scope),
                            holding_duration704(scope),turnover705(scope),rates,interval,
                            assume_iid,sha256(encoded.encode("utf-8")).hexdigest())
