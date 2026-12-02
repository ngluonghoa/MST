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

