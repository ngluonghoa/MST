"""Synthetic matched benchmark transaction-cost attribution, never real-market authority."""
from dataclasses import dataclass
from fractions import Fraction

from .synthetic_execution659 import SimulatedFill665, VenueTerms661, fill_cash667


@dataclass(frozen=True)
class FillCost1079:
    fill: SimulatedFill665
    gross: Fraction
    commission: Fraction
    tax: Fraction
    slippage: Fraction
    cash_delta: Fraction


def fill1079(fill: SimulatedFill665, terms: VenueTerms661, multiplier: Fraction) -> FillCost1079:
    if type(multiplier) is not Fraction or multiplier <= 0:
        raise ValueError("MST_1079_EXACT_POSITIVE_UNITS")
    cash = fill_cash667(fill,terms,fill.known_utc)
    return FillCost1079(fill,cash.gross*multiplier,cash.commission*multiplier,
                        cash.tax*multiplier,cash.slippage*multiplier,cash.cash_delta*multiplier)


from .synthetic_settled919 import Replay925
from .synthetic_shared_budget899 import _fills900
from .synthetic_shared_sale909 import lots909
from .vn_backtest_execution_fixture import VNAction


def buys1080(replay: Replay925) -> tuple[FillCost1079,...]:
    if type(replay) is not Replay925:
        raise ValueError("MST_1080_EXACT_REPLAY")
    budget = replay.plan.buys.budget
    rows = tuple(fill1079(f,r.terms,Fraction(r.unit_multiplier)) for f,r in _fills900(budget))
    cost = {(r.fill.order_id,r.fill.observation_id):-r.cash_delta for r in rows}
    lots = {l.key:l.cost for l in lots909(replay.plan.buys)}
    if len(cost)!=len(rows) or cost!=lots:
        raise ValueError("MST_1080_EXACT_ACQUISITION_COST")
    if any(r.fill.action is not VNAction.BUY or r.tax for r in rows):
        raise ValueError("MST_1080_EXACT_BUY_SIDE")
    return rows


from .synthetic_constrained_cash929 import sales929


def sells1081(replay: Replay925) -> tuple[FillCost1079,...]:
    sales = sales929(replay)
    terms = {p.evidence.session.session_index:p.evidence.terms
             for p in replay.plan.sells.orders.calendar.pools}
    multiplier = Fraction(replay.plan.buys.budget.config.unit_multiplier)
    rows: list[FillCost1079] = []
    for sale in sales:
        f = sale.fill
        if f.session_index not in terms or f.action is not VNAction.EXIT_LONG_SELL:
            raise ValueError("MST_1081_EXACT_SESSION_SIDE")
        row = fill1079(f,terms[f.session_index],multiplier)
        if row.cash_delta != sale.proceeds:
            raise ValueError("MST_1081_EXACT_SALE_PROCEEDS")
        rows.append(row)
    return tuple(rows)


@dataclass(frozen=True)
class CostTotals1082:
    buy_gross: Fraction
    sell_gross: Fraction
    buy_commission: Fraction
    sell_commission: Fraction
    sell_tax: Fraction
    buy_slippage: Fraction
    sell_slippage: Fraction
    gross_pnl: Fraction
    total_cost: Fraction
    net_pnl: Fraction


def totals1082(rows: tuple[FillCost1079,...]) -> CostTotals1082:
    if any(type(r) is not FillCost1079 for r in rows):
        raise ValueError("MST_1082_EXACT_FILL_COST")
    buy = tuple(r for r in rows if r.fill.action is VNAction.BUY)
    sell = tuple(r for r in rows if r.fill.action is VNAction.EXIT_LONG_SELL)
    if len(buy)+len(sell)!=len(rows) or sum(r.fill.shares for r in buy)!=sum(r.fill.shares for r in sell):
        raise ValueError("MST_1082_FLAT_BOOK_INVENTORY")
    bg = sum((r.gross for r in buy),Fraction(0))
    sg = sum((r.gross for r in sell),Fraction(0))
    bc = sum((r.commission for r in buy),Fraction(0))
    sc = sum((r.commission for r in sell),Fraction(0))
    tax = sum((r.tax for r in sell),Fraction(0))
    bs = sum((r.slippage for r in buy),Fraction(0))
    ss = sum((r.slippage for r in sell),Fraction(0))
    cost = bc+sc+tax+bs+ss
    if sg-bg-cost!=sum((r.cash_delta for r in rows),Fraction(0)):
        raise ValueError("MST_1082_EXACT_NET_PNL")
    return CostTotals1082(bg,sg,bc,sc,tax,bs,ss,sg-bg,cost,sg-bg-cost)


def book1082(replay: Replay925) -> CostTotals1082:
    return totals1082(buys1080(replay)+sells1081(replay))


from .synthetic_multi_cycles1029 import Closed1029


@dataclass(frozen=True)
class CycleCosts1083:
    rows: tuple[FillCost1079,...]
    totals: CostTotals1082


def cycle1083(cycle: Closed1029) -> CycleCosts1083:
    if type(cycle) is not Closed1029:
        raise ValueError("MST_1083_EXACT_SETTLED_CYCLE")
    cycle.__post_init__()
    rows: list[FillCost1079] = []
    for book in cycle.plan.books:
        fills = buys1080(book.replay)+sells1081(book.replay)
        totals1082(fills)
        rows.extend(fills)
    combined = tuple(rows)
    keys = tuple((r.fill.order_id,r.fill.observation_id) for r in combined)
    if len(keys)!=len(set(keys)):
        raise ValueError("MST_1083_EXACT_GLOBAL_FILL_IDENTITY")
    totals = totals1082(combined)
    if totals.net_pnl!=cycle.settled_cash-cycle.plan.buys.plan.config.initial_cash:
        raise ValueError("MST_1083_EXACT_SETTLED_CASH")
    return CycleCosts1083(combined,totals)


from .synthetic_multi_cycles1029 import Chain1032


@dataclass(frozen=True)
class ChainCosts1084:
    initial_cash: Fraction
    cycles: tuple[CycleCosts1083,...]
    totals: CostTotals1082


def chain1084(chain: Chain1032) -> ChainCosts1084:
    if type(chain) is not Chain1032:
        raise ValueError("MST_1084_EXACT_CHAIN")
    chain.__post_init__()
    cycles = tuple(cycle1083(c) for c in chain.cycles)
    rows = tuple(r for c in cycles for r in c.rows)
    keys = tuple((r.fill.order_id,r.fill.observation_id) for r in rows)
    if len(keys)!=len(set(keys)):
        raise ValueError("MST_1084_EXACT_CHAIN_FILL_IDENTITY")
    total = totals1082(rows)
    if total.net_pnl!=chain.final_cash-chain.initial_cash:
        raise ValueError("MST_1084_EXACT_CHAIN_CAPITAL")
    return ChainCosts1084(chain.initial_cash,cycles,total)


@dataclass(frozen=True)
class VenueCosts1085:
    venue: str
    totals: CostTotals1082


def venues1085(chain: ChainCosts1084) -> tuple[VenueCosts1085,...]:
    if type(chain) is not ChainCosts1084:
        raise ValueError("MST_1085_EXACT_CHAIN_COSTS")
    rows = tuple(r for c in chain.cycles for r in c.rows)
    names = sorted({r.fill.venue for r in rows})
    result = tuple(VenueCosts1085(v,totals1082(tuple(r for r in rows if r.fill.venue==v))) for v in names)
    if sum((r.totals.net_pnl for r in result),Fraction(0))!=chain.totals.net_pnl:
        raise ValueError("MST_1085_EXACT_VENUE_NET_PNL")
    if sum((r.totals.total_cost for r in result),Fraction(0))!=chain.totals.total_cost:
        raise ValueError("MST_1085_EXACT_VENUE_COST")
    return result


from .synthetic_chain_benchmark1049 import Study1050, matched1052


@dataclass(frozen=True)
class CostDelta1086:
    gross_pnl_delta: Fraction
    total_cost_delta: Fraction
    net_pnl_delta: Fraction
    gross_return_delta: Fraction
    cost_return_delta: Fraction
    net_return_delta: Fraction


def delta1086(a: CostTotals1082, b: CostTotals1082, capital: Fraction) -> CostDelta1086:
    if type(capital) is not Fraction or capital<=0:
        raise ValueError("MST_1086_COMMON_POSITIVE_CAPITAL")
    gross = a.gross_pnl-b.gross_pnl
    cost = a.total_cost-b.total_cost
    net = a.net_pnl-b.net_pnl
    if gross-cost!=net:
        raise ValueError("MST_1086_EXACT_GROSS_NET_EFFECT")
    return CostDelta1086(gross,cost,net,gross/capital,cost/capital,net/capital)


@dataclass(frozen=True)
class PairedCosts1086:
    primary: ChainCosts1084
    reference: ChainCosts1084
    delta: CostDelta1086


def paired1086(study: Study1050) -> PairedCosts1086:
    matched1052(study)
    a = chain1084(study.primary)
    b = a if study.primary is study.reference else chain1084(study.reference)
    if a.initial_cash!=b.initial_cash:
        raise ValueError("MST_1086_MATCHED_FUNDING")
    return PairedCosts1086(a,b,delta1086(a.totals,b.totals,a.initial_cash))


@dataclass(frozen=True)
class CycleCostDelta1087:
    index: int
    effect: CostDelta1086


def cycles1087(pair: PairedCosts1086) -> tuple[CycleCostDelta1087,...]:
    if type(pair) is not PairedCosts1086:
        raise ValueError("MST_1087_EXACT_PAIR")
    a,b = pair.primary,pair.reference
    if not a.cycles or len(a.cycles)!=len(b.cycles) or a.initial_cash!=b.initial_cash:
        raise ValueError("MST_1087_EXACT_CYCLE_INVENTORY")
    rows = tuple(CycleCostDelta1087(i,delta1086(x.totals,y.totals,a.initial_cash))
                 for i,(x,y) in enumerate(zip(a.cycles,b.cycles)))
    summed = (sum((r.effect.gross_return_delta for r in rows),Fraction(0)),
              sum((r.effect.cost_return_delta for r in rows),Fraction(0)),
              sum((r.effect.net_return_delta for r in rows),Fraction(0)))
    if summed!=(pair.delta.gross_return_delta,pair.delta.cost_return_delta,pair.delta.net_return_delta):
        raise ValueError("MST_1087_EXACT_ADDITIVE_RETURN")
    return rows


from dataclasses import asdict
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class CostReport1088:
    digest: str
    baseline_id: str
    paired: PairedCosts1086
    primary_venues: tuple[VenueCosts1085,...]
    reference_venues: tuple[VenueCosts1085,...]
    cycles: tuple[CycleCostDelta1087,...]
    scope: str = "SYNTHETIC_MATCHED_TRANSACTION_COST_ONLY"
    real_costs_verified: bool = False
    historical_performance_verified: bool = False
    decision: str = "NO_TRADE"


def report1088(study: Study1050) -> CostReport1088:
    p = paired1086(study)
    if p.delta.net_return_delta!=(study.primary.final_cash-study.reference.final_cash)/study.primary.initial_cash:
        raise ValueError("MST_1088_EXACT_TERMINAL_CASH_DELTA")
    return CostReport1088(_digest849({"study":asdict(study)}),study.benchmark.baseline_id,p,
                          venues1085(p.primary),venues1085(p.reference),cycles1087(p))
