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

