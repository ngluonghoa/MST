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


@dataclass(frozen=True)
class ClosedLot940:
    key: LotKey909
    shares: int
    net_pnl: Fraction
    modeled_risk: Fraction

    @property
    def net_r(self) -> Fraction:
        return self.net_pnl / self.modeled_risk


def _closed940(lots: tuple[Lot909, ...], rows: tuple[AllocationOutcome939, ...]) -> tuple[ClosedLot940, ...]:
    grouped: dict[LotKey909, list[AllocationOutcome939]] = {}
    for row in rows:
        grouped.setdefault(row.lot_key, []).append(row)
    closed = []
    for lot in lots:
        matched = grouped.get(lot.key, [])
        shares = sum(a.shares for a in matched)
        if shares == lot.acquisition.shares:
            closed.append(ClosedLot940(lot.key, shares, sum((a.net_pnl for a in matched), Fraction(0)),
                sum((a.modeled_risk for a in matched), Fraction(0))))
    return tuple(closed)


def closed_lots940(replay: Replay925) -> tuple[ClosedLot940, ...]:
    return _closed940(*_inputs939(replay))


from .synthetic_portfolio_metrics699 import OutcomeDistribution702


def _distribution941(lots: tuple[ClosedLot940, ...]) -> OutcomeDistribution702:
    return OutcomeDistribution702(sum(x.net_pnl > 0 for x in lots),
                                  sum(x.net_pnl < 0 for x in lots),
                                  sum(x.net_pnl == 0 for x in lots))


def distribution941(replay: Replay925) -> OutcomeDistribution702:
    return _distribution941(closed_lots940(replay))


from .synthetic_portfolio_metrics699 import OutcomeQuality703


def _quality942(lots: tuple[ClosedLot940, ...]) -> OutcomeQuality703:
    gains = sum((x.net_pnl for x in lots if x.net_pnl > 0), Fraction(0))
    losses = sum((-x.net_pnl for x in lots if x.net_pnl < 0), Fraction(0))
    mean = sum((x.net_r for x in lots), Fraction(0)) / len(lots) if lots else None
    return OutcomeQuality703(len(lots), mean, gains, losses, gains / losses if losses else None)


def quality942(replay: Replay925) -> OutcomeQuality703:
    return _quality942(closed_lots940(replay))


from .synthetic_portfolio_metrics699 import HoldingDuration704


def _holding943(lots: tuple[Lot909, ...], rows: tuple[AllocationOutcome939, ...]) -> HoldingDuration704:
    sold = sum(a.shares for a in rows)
    remaining = sum(lot.acquisition.shares for lot in lots) - sold
    if not sold:
        return HoldingDuration704(0, remaining, None, None, None)
    weighted = sum((a.holding_seconds * a.shares for a in rows), Fraction(0)) / sold
    return HoldingDuration704(sold, remaining, weighted, min(a.holding_seconds for a in rows),
                              max(a.holding_seconds for a in rows))


def holding943(replay: Replay925) -> HoldingDuration704:
    return _holding943(*_inputs939(replay))


from .synthetic_portfolio_metrics699 import Turnover705


def turnover944(replay: Replay925) -> Turnover705:
    sales = sales929(replay)
    lots = lots909(replay.plan.buys)
    config = replay.plan.buys.budget.config
    multiplier = Fraction(config.unit_multiplier)
    buy = sum((Fraction(lot.acquisition.price) * lot.acquisition.shares for lot in lots), Fraction(0)) * multiplier
    sell = sum((Fraction(s.fill.price) * s.fill.shares for s in sales), Fraction(0)) * multiplier
    return Turnover705(buy, sell, config.initial_cash, (buy + sell) / config.initial_cash)


from .synthetic_settled919 import orders926
from .synthetic_portfolio_metrics699 import FillRates707


def _rates945(quantities: tuple[tuple[int, int], ...]) -> FillRates707:
    count = len(quantities)
    full = sum(remaining == 0 for _, remaining in quantities)
    partial = sum(0 < filled and remaining > 0 for filled, remaining in quantities)
    requested = sum(filled + remaining for filled, remaining in quantities)
    executed = sum(filled for filled, _ in quantities)
    return FillRates707(count, full + partial, full, partial, count - full - partial,
        requested, executed, Fraction(full + partial, count) if count else None,
        Fraction(full, count) if count else None, Fraction(executed, requested) if requested else None)


def _sell_quantities945(replay: Replay925) -> tuple[tuple[int, int], ...]:
    return tuple((x.state.filled, x.state.remaining) for x in orders926(replay))


def sell_rates945(replay: Replay925) -> FillRates707:
    return _rates945(_sell_quantities945(replay))


from .synthetic_shared_sessions889 import lifecycle896


@dataclass(frozen=True)
class OrderMetrics946:
    buy: FillRates707
    sell: FillRates707
    combined: FillRates707


def order_rates946(replay: Replay925) -> OrderMetrics946:
    sell = _sell_quantities945(replay)
    buy = tuple((x.state.filled, x.state.remaining) for x in lifecycle896(replay.plan.buys.budget.replay))
    return OrderMetrics946(_rates945(buy), _rates945(sell), _rates945(buy + sell))


from .synthetic_portfolio_metrics699 import nominal_wilson708


@dataclass(frozen=True)
class Nominal947:
    closed_win_interval: tuple[float, float] | None
    buy_any_fill_interval: tuple[float, float] | None
    sell_any_fill_interval: tuple[float, float] | None
    iid_assumed_not_verified: bool


def _nominal947(distribution: OutcomeDistribution702, orders: OrderMetrics946, *, assume_iid: bool) -> Nominal947:
    return Nominal947(
        nominal_wilson708(distribution.wins, distribution.count, assume_iid=assume_iid),
        nominal_wilson708(orders.buy.any_fill_orders, orders.buy.tracked_orders, assume_iid=assume_iid),
        nominal_wilson708(orders.sell.any_fill_orders, orders.sell.tracked_orders, assume_iid=assume_iid),
        assume_iid)


def uncertainty947(replay: Replay925, *, assume_iid: bool) -> Nominal947:
    return _nominal947(distribution941(replay), order_rates946(replay), assume_iid=assume_iid)


from dataclasses import asdict
from .synthetic_constrained_cash929 import CashEvidence930, CostEquity935, reconcile937
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class Report948:
    digest: str
    equity: CostEquity935
    distribution: OutcomeDistribution702
    quality: OutcomeQuality703
    holding: HoldingDuration704
    turnover: Turnover705
    orders: OrderMetrics946
    uncertainty: Nominal947

    @property
    def decision(self) -> str:
        return "NO_TRADE"

    @property
    def historical_performance_verified(self) -> bool:
        return False

    @property
    def market_drawdown_verified(self) -> bool:
        return False


def report948(evidence: CashEvidence930, *, assume_iid: bool) -> Report948:
    equity = reconcile937(evidence)
    replay = evidence.replay
    lots, rows = _inputs939(replay)
    closed = _closed940(lots, rows)
    distribution = _distribution941(closed)
    holding = _holding943(lots, rows)
    orders = order_rates946(replay)
    if (sum((a.net_pnl for a in rows), Fraction(0)) != equity.realized_pnl
            or holding.remaining_shares != equity.remaining_shares
            or holding.realized_shares != orders.sell.executed_shares):
        raise ValueError("MST_948_EXACT_SETTLEMENT_METRIC_RECONCILIATION")
    nominal = _nominal947(distribution, orders, assume_iid=assume_iid)
    return Report948(_digest849({"evidence": asdict(evidence), "assume_iid": assume_iid}),
        equity, distribution, _quality942(closed), holding, turnover944(replay), orders, nominal)
