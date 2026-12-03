"""Synthetic metrics for settlement-constrained execution; no market performance authority."""
from dataclasses import dataclass
from fractions import Fraction

from .synthetic_constrained_cash929 import sales929
from .synthetic_settled919 import Replay925
from .synthetic_shared_sale909 import LotKey909, Lot909, lots909


@dataclass(frozen=True)
class AllocationOutcome939:
    lot_key: LotKey909
    sale_key: LotKey909
    shares: int
    cost: Fraction
    proceeds: Fraction
    modeled_risk: Fraction
    holding_seconds: Fraction

    @property
    def net_pnl(self) -> Fraction:
        return self.proceeds - self.cost


def _inputs939(replay: Replay925) -> tuple[tuple[Lot909, ...], tuple[AllocationOutcome939, ...]]:
    sales = sales929(replay)
    lots = lots909(replay.plan.buys)
    by_key = {lot.key: lot for lot in lots}
    risks = {r.order.order_id: r.risk_per_share for r in replay.plan.buys.budget.risks}
    rows = []
    for sale in sales:
        for a in sale.allocations:
            lot = by_key[a.key]
            duration = sale.fill.event_utc - lot.acquisition.event_utc
            seconds = Fraction(duration.days * 86400 + duration.seconds) + Fraction(duration.microseconds, 1000000)
            risk = risks[lot.acquisition.order_id] * a.shares
            if seconds < 0 or risk <= 0:
                raise ValueError("MST_939_CAUSAL_POSITIVE_RISK")
            rows.append(AllocationOutcome939(a.key, (sale.fill.order_id, sale.fill.observation_id), a.shares,
                a.cost, sale.proceeds * Fraction(a.shares, sale.fill.shares), risk, seconds))
    return lots, tuple(rows)


def allocations939(replay: Replay925) -> tuple[AllocationOutcome939, ...]:
    return _inputs939(replay)[1]
