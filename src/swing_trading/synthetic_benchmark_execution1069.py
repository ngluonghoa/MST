"""Matched synthetic execution evidence; no live or market performance authority."""
from dataclasses import dataclass
from fractions import Fraction

from .synthetic_multi_cycles1029 import Closed1029
from .synthetic_multi_metrics1009 import outcomes1009, turnover1015, rates1016
from .synthetic_constrained_metrics939 import ClosedLot940, OrderMetrics946, _closed940, _holding943
from .synthetic_portfolio_metrics699 import HoldingDuration704, Turnover705


@dataclass(frozen=True)
class CycleEvidence1069:
    lots: tuple[ClosedLot940, ...]
    holding: HoldingDuration704
    turnover: Turnover705
    orders: OrderMetrics946
    net_pnl: Fraction


def cycle1069(cycle: Closed1029) -> CycleEvidence1069:
    if type(cycle) is not Closed1029:
        raise ValueError("MST_1069_EXACT_CYCLE")
    cycle.__post_init__()
    books = outcomes1009(cycle.plan)
    lots = tuple(l for b in books for l in _closed940(b.lots,b.allocations))
    holding = _holding943(tuple(l for b in books for l in b.lots),
                          tuple(a for b in books for a in b.allocations))
    orders = rates1016(cycle.plan)
    pnl = sum((l.net_pnl for l in lots),Fraction(0))
    if holding.remaining_shares or holding.realized_shares != sum(l.shares for l in lots):
        raise ValueError("MST_1069_EXACT_CLOSED_SHARES")
    if holding.realized_shares != orders.sell.executed_shares:
        raise ValueError("MST_1069_EXACT_SOLD_SHARES")
    if pnl != cycle.settled_cash-cycle.plan.buys.plan.config.initial_cash:
        raise ValueError("MST_1069_EXACT_CASH_PNL")
    return CycleEvidence1069(lots,holding,turnover1015(cycle.plan),orders,pnl)


from .synthetic_chain_benchmark1049 import Study1050, matched1052


@dataclass(frozen=True)
class Pair1070:
    index: int
    primary: CycleEvidence1069
    reference: CycleEvidence1069


def paired1070(study: Study1050) -> tuple[Pair1070, ...]:
    matched1052(study)
    pairs = []
    for i,(a,b) in enumerate(zip(study.primary.cycles,study.reference.cycles)):
        left = cycle1069(a)
        right = left if a is b else cycle1069(b)
        pairs.append(Pair1070(i,left,right))
    return tuple(pairs)


from .synthetic_constrained_metrics939 import _distribution941
from .synthetic_portfolio_metrics699 import OutcomeDistribution702


def _ordered1071(pairs: tuple[Pair1070,...]) -> None:
    if type(pairs) is not tuple or not 1 <= len(pairs) <= 64:
        raise ValueError("MST_1071_BOUNDED_PAIRS")
    if any(type(p) is not Pair1070 or p.index != i for i,p in enumerate(pairs)):
        raise ValueError("MST_1071_EXACT_CYCLE_ORDER")


@dataclass(frozen=True)
class Outcomes1071:
    primary: OutcomeDistribution702
    reference: OutcomeDistribution702


def outcomes1071(pairs: tuple[Pair1070,...]) -> Outcomes1071:
    _ordered1071(pairs)
    a = tuple(l for p in pairs for l in p.primary.lots)
    b = tuple(l for p in pairs for l in p.reference.lots)
    return Outcomes1071(_distribution941(a),_distribution941(b))


from .synthetic_constrained_metrics939 import _quality942
from .synthetic_portfolio_metrics699 import OutcomeQuality703


def _delta1072(a: Fraction | None, b: Fraction | None) -> Fraction | None:
    return None if a is None or b is None else a-b


@dataclass(frozen=True)
class Quality1072:
    primary: OutcomeQuality703
    reference: OutcomeQuality703
    expectancy_delta: Fraction | None
    profit_factor_delta: Fraction | None


def quality1072(pairs: tuple[Pair1070,...]) -> Quality1072:
    _ordered1071(pairs)
    a = _quality942(tuple(l for p in pairs for l in p.primary.lots))
    b = _quality942(tuple(l for p in pairs for l in p.reference.lots))
    return Quality1072(a,b,_delta1072(a.expectancy_net_r,b.expectancy_net_r),
                       _delta1072(a.profit_factor,b.profit_factor))


def _holding1073(rows: tuple[HoldingDuration704,...]) -> HoldingDuration704:
    if any(r.remaining_shares for r in rows):
        raise ValueError("MST_1073_SETTLED_HOLDING_ONLY")
    used = tuple(r for r in rows if r.realized_shares)
    shares = sum(r.realized_shares for r in used)
    if not shares:
        return HoldingDuration704(0,0,None,None,None)
    total = Fraction(0)
    lows: list[Fraction] = []
    highs: list[Fraction] = []
    for r in used:
        if r.weighted_mean_seconds is None or r.min_seconds is None or r.max_seconds is None:
            raise ValueError("MST_1073_EXACT_DURATION_SUPPORT")
        total += r.weighted_mean_seconds*r.realized_shares
        lows.append(r.min_seconds)
        highs.append(r.max_seconds)
    return HoldingDuration704(shares,0,total/shares,min(lows),max(highs))


@dataclass(frozen=True)
class Holding1073:
    primary: HoldingDuration704
    reference: HoldingDuration704
    mean_seconds_delta: Fraction | None


def holding1073(pairs: tuple[Pair1070,...]) -> Holding1073:
    _ordered1071(pairs)
    a = _holding1073(tuple(p.primary.holding for p in pairs))
    b = _holding1073(tuple(p.reference.holding for p in pairs))
    return Holding1073(a,b,_delta1072(a.weighted_mean_seconds,b.weighted_mean_seconds))


from .synthetic_cycles749 import ChainTurnover755


def _turnover1074(rows: tuple[Turnover705,...]) -> ChainTurnover755:
    initial = rows[0].initial_capital
    if initial <= 0:
        raise ValueError("MST_1074_POSITIVE_INITIAL_CAPITAL")
    buy = sum((r.gross_buy_notional for r in rows),Fraction(0))
    sell = sum((r.gross_sell_notional for r in rows),Fraction(0))
    return ChainTurnover755(buy,sell,initial,(buy+sell)/initial)


@dataclass(frozen=True)
class Turnover1074:
    primary: ChainTurnover755
    reference: ChainTurnover755
    two_sided_delta: Fraction


def turnover1074(pairs: tuple[Pair1070,...]) -> Turnover1074:
    _ordered1071(pairs)
    a = _turnover1074(tuple(p.primary.turnover for p in pairs))
    b = _turnover1074(tuple(p.reference.turnover for p in pairs))
    if a.initial_cash != b.initial_cash:
        raise ValueError("MST_1074_COMMON_INITIAL_CAPITAL")
    return Turnover1074(a,b,a.two_sided_turnover-b.two_sided_turnover)


from .synthetic_portfolio_metrics699 import FillRates707


def _pool_rates1075(rows: tuple[FillRates707,...]) -> FillRates707:
    count = sum(r.tracked_orders for r in rows)
    any_fill = sum(r.any_fill_orders for r in rows)
    full = sum(r.fully_filled_orders for r in rows)
    partial = sum(r.partial_orders for r in rows)
    zero = sum(r.zero_fill_orders for r in rows)
    requested = sum(r.requested_shares for r in rows)
    executed = sum(r.executed_shares for r in rows)
    if count != full+partial+zero or any_fill != full+partial or not 0 <= executed <= requested:
        raise ValueError("MST_1075_EXACT_ORDER_DENOMINATORS")
    return FillRates707(count,any_fill,full,partial,zero,requested,executed,
                        Fraction(any_fill,count) if count else None,
                        Fraction(full,count) if count else None,
                        Fraction(executed,requested) if requested else None)


def _orders1075(rows: tuple[OrderMetrics946,...]) -> OrderMetrics946:
    buy = _pool_rates1075(tuple(r.buy for r in rows))
    sell = _pool_rates1075(tuple(r.sell for r in rows))
    combined = _pool_rates1075(tuple(r.combined for r in rows))
    if combined != _pool_rates1075((buy,sell)):
        raise ValueError("MST_1075_EXACT_SIDE_TOTALS")
    return OrderMetrics946(buy,sell,combined)


@dataclass(frozen=True)
class Execution1075:
    primary: OrderMetrics946
    reference: OrderMetrics946


def execution1075(pairs: tuple[Pair1070,...]) -> Execution1075:
    _ordered1071(pairs)
    return Execution1075(_orders1075(tuple(p.primary.orders for p in pairs)),
                         _orders1075(tuple(p.reference.orders for p in pairs)))


@dataclass(frozen=True)
class RateDelta1076:
    any_fill_delta: Fraction | None
    full_fill_delta: Fraction | None
    share_fill_delta: Fraction | None
    zero_fill_order_delta: int


def _rate_delta1076(a: FillRates707, b: FillRates707) -> RateDelta1076:
    return RateDelta1076(_delta1072(a.any_fill_rate,b.any_fill_rate),
                         _delta1072(a.full_fill_rate,b.full_fill_rate),
                         _delta1072(a.share_fill_rate,b.share_fill_rate),
                         a.zero_fill_orders-b.zero_fill_orders)


@dataclass(frozen=True)
class ExecutionDelta1076:
    buy: RateDelta1076
    sell: RateDelta1076
    combined: RateDelta1076


def execution_delta1076(metrics: Execution1075) -> ExecutionDelta1076:
    if type(metrics) is not Execution1075:
        raise ValueError("MST_1076_EXACT_EXECUTION")
    a,b = metrics.primary,metrics.reference
    return ExecutionDelta1076(_rate_delta1076(a.buy,b.buy),_rate_delta1076(a.sell,b.sell),
                              _rate_delta1076(a.combined,b.combined))


@dataclass(frozen=True)
class CycleEffect1077:
    index: int
    primary_closed: int
    reference_closed: int
    expectancy_delta: Fraction | None


def effects1077(pairs: tuple[Pair1070,...]) -> tuple[CycleEffect1077,...]:
    _ordered1071(pairs)
    result = []
    for p in pairs:
        a,b = _quality942(p.primary.lots),_quality942(p.reference.lots)
        result.append(CycleEffect1077(p.index,a.closed_count,b.closed_count,
                                     _delta1072(a.expectancy_net_r,b.expectancy_net_r)))
    return tuple(result)


from dataclasses import asdict
from .synthetic_manifest849 import _digest849
from .synthetic_experiment709 import BootstrapPolicy716, nominal_mean_interval716


@dataclass(frozen=True)
class EffectUncertainty1078:
    cycle_count: int
    defined_count: int
    interval: tuple[Fraction,Fraction] | None
    independence_verified: bool = False


def uncertainty1078(effects: tuple[CycleEffect1077,...], policy: BootstrapPolicy716) -> EffectUncertainty1078:
    if type(policy) is not BootstrapPolicy716:
        raise ValueError("MST_1078_EXACT_POLICY")
    policy.__post_init__()
    values = tuple(e.expectancy_delta for e in effects if e.expectancy_delta is not None)
    interval = nominal_mean_interval716(values,policy) if len(values)==len(effects) else None
    return EffectUncertainty1078(len(effects),len(values),interval)


@dataclass(frozen=True)
class ExecutionReport1078:
    digest: str
    baseline_id: str
    outcomes: Outcomes1071
    quality: Quality1072
    holding: Holding1073
    turnover: Turnover1074
    execution: Execution1075
    deltas: ExecutionDelta1076
    effects: tuple[CycleEffect1077,...]
    uncertainty: EffectUncertainty1078
    scope: str = "SYNTHETIC_MATCHED_SETTLED_EXECUTION_ONLY"
    historical_performance_verified: bool = False
    decision: str = "NO_TRADE"


def report1078(study: Study1050, policy: BootstrapPolicy716) -> ExecutionReport1078:
    pairs = paired1070(study)
    effects = effects1077(pairs)
    execution = execution1075(pairs)
    outcomes,quality = outcomes1071(pairs),quality1072(pairs)
    if (outcomes.primary.count,outcomes.reference.count)!=(quality.primary.closed_count,quality.reference.closed_count):
        raise ValueError("MST_1078_EXACT_CLOSED_COUNTS")
    digest = _digest849({"study":asdict(study),"policy":asdict(policy)})
    return ExecutionReport1078(digest,study.benchmark.baseline_id,outcomes,quality,holding1073(pairs),
                               turnover1074(pairs),execution,execution_delta1076(execution),
                               effects,uncertainty1078(effects,policy))
